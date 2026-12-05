from django.urls import path
from . import views as v

urlpatterns = [
    path("", v.dashboard, name="dashboard"),
    path("records/", v.RecordListView.as_view(), name="record_list"),
    path("records/new/", v.RecordCreateView.as_view(), name="record_create"),
    path("records/export/", v.export_csv, name="record_export"),
    path("records/<int:pk>/", v.RecordDetailView.as_view(), name="record_detail"),
    path("records/<int:pk>/edit/", v.RecordUpdateView.as_view(), name="record_update"),
    path("records/<int:pk>/delete/", v.RecordDeleteView.as_view(), name="record_delete"),
    path("categories/", v.CategoryListView.as_view(), name="category_list"),
    path("categories/new/", v.CategoryCreateView.as_view(), name="category_create"),
    path("categories/<int:pk>/edit/", v.CategoryUpdateView.as_view(), name="category_update"),
    path("categories/<int:pk>/delete/", v.CategoryDeleteView.as_view(), name="category_delete"),
]
