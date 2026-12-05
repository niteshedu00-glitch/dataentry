from django.contrib import admin
from .models import Category, Record

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at")
    search_fields = ("name", "owner__username")

@admin.register(Record)
class RecordAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "category", "amount", "status", "date")
    list_filter = ("status", "category")
    search_fields = ("title", "description", "owner__username")
    date_hierarchy = "date"
