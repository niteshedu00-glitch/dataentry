import csv
from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CategoryForm, RecordForm
from .models import Category, Record

class OwnedMixin(LoginRequiredMixin):
    """Every query is limited to the logged-in user's own data."""
    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)

class OwnerFormMixin:
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, self.success_text)
        return super().form_valid(form)

def filtered_records(request):
    qs = Record.objects.filter(owner=request.user).select_related("category")
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    category = request.GET.get("category", "")
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if status in Record.Status.values:
        qs = qs.filter(status=status)
    if category.isdigit():
        qs = qs.filter(category_id=int(category))
    return qs

@login_required
def dashboard(request):
    qs = Record.objects.filter(owner=request.user)
    totals = qs.aggregate(count=Count("id"), amount=Sum("amount"))
    by_status = {row["status"]: row["n"] for row in qs.values("status").annotate(n=Count("id"))}
    status_counts = [(label, by_status.get(value, 0), value) for value, label in Record.Status.choices]

    since = date.today().replace(day=1)
    months = []
    y, m = since.year, since.month
    for _ in range(6):
        months.append(date(y, m, 1))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    months.reverse()
    monthly = {r["m"].date() if hasattr(r["m"], "date") else r["m"]: r["total"]
               for r in qs.filter(date__gte=months[0]).annotate(m=TruncMonth("date"))
               .values("m").annotate(total=Sum("amount"))}
    chart = {
        "labels": [d.strftime("%b %Y") for d in months],
        "values": [float(monthly.get(d, 0) or 0) for d in months],
    }
    top_categories = (qs.values("category__name").annotate(total=Sum("amount"), n=Count("id"))
                      .order_by("-total")[:5])

    return render(request, "dashboard.html", {
        "total_records": totals["count"],
        "total_amount": totals["amount"] or 0,
        "status_counts": status_counts,
        "recent": qs.select_related("category")[:6],
        "chart": chart,
        "top_categories": top_categories,
    })

class RecordListView(OwnedMixin, ListView):
    model = Record
    template_name = "records/record_list.html"
    paginate_by = 10

    def get_queryset(self):
        return filtered_records(self.request)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        params = self.request.GET.copy()
        params.pop("page", None)
        ctx.update({
            "categories": Category.objects.filter(owner=self.request.user),
            "statuses": Record.Status.choices,
            "querystring": params.urlencode(),
            "filters": self.request.GET,
        })
        return ctx

class RecordDetailView(OwnedMixin, DetailView):
    model = Record
    template_name = "records/record_detail.html"

class CategoryHintMixin:
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories_exist"] = Category.objects.filter(owner=self.request.user).exists()
        return ctx

class RecordCreateView(OwnedMixin, CategoryHintMixin, OwnerFormMixin, CreateView):
    model = Record
    form_class = RecordForm
    template_name = "records/record_form.html"
    success_text = "Record added."

class RecordUpdateView(OwnedMixin, CategoryHintMixin, OwnerFormMixin, UpdateView):
    model = Record
    form_class = RecordForm
    template_name = "records/record_form.html"
    success_text = "Changes saved."

class RecordDeleteView(OwnedMixin, DeleteView):
    model = Record
    template_name = "records/confirm_delete.html"
    success_url = reverse_lazy("record_list")

    def form_valid(self, form):
        messages.success(self.request, "Record deleted.")
        return super().form_valid(form)

@login_required
def export_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="records.csv"'
    writer = csv.writer(response)
    writer.writerow(["Title", "Category", "Amount", "Status", "Date", "Description"])
    for r in filtered_records(request).iterator():
        # Prefix risky cells so spreadsheets do not run them as formulas
        def safe(v):
            v = str(v)
            return "'" + v if v[:1] in ("=", "+", "-", "@") else v
        writer.writerow([safe(r.title), r.category or "", r.amount, r.get_status_display(), r.date, safe(r.description)])
    return response

# ----- categories -----
class CategoryListView(OwnedMixin, ListView):
    model = Category
    template_name = "records/category_list.html"

    def get_queryset(self):
        return super().get_queryset().annotate(n=Count("records"))

class CategoryCreateView(OwnedMixin, OwnerFormMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "records/category_form.html"
    success_url = reverse_lazy("category_list")
    success_text = "Category added."

class CategoryUpdateView(OwnedMixin, OwnerFormMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = "records/category_form.html"
    success_url = reverse_lazy("category_list")
    success_text = "Changes saved."

class CategoryDeleteView(OwnedMixin, DeleteView):
    model = Category
    template_name = "records/confirm_delete.html"
    success_url = reverse_lazy("category_list")

    def form_valid(self, form):
        messages.success(self.request, "Category deleted. Its records are kept without a category.")
        return super().form_valid(form)
