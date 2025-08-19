from django.contrib import admin

from .models import Category, Transaction, Budget


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "user")
    list_filter = ("kind",)
    search_fields = ("name",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("date", "amount", "category", "user")
    list_filter = ("category__kind", "date")
    search_fields = ("description",)
    autocomplete_fields = ("category",)
    date_hierarchy = "date"


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ("month", "category", "amount", "user")
    list_filter = ("month", "category__kind")
    autocomplete_fields = ("category",)
