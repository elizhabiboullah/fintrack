from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import date


class Category(models.Model):
    INCOME = 'INCOME'
    EXPENSE = 'EXPENSE'
    KIND_CHOICES = [
        (INCOME, 'Income'),
        (EXPENSE, 'Expense'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    kind = models.CharField(max_length=7, choices=KIND_CHOICES, default=EXPENSE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('user', 'name', 'kind'),)
        indexes = [
            models.Index(fields=['user', 'kind', 'name']),
        ]
        ordering = ['kind', 'name']

    def __str__(self) -> str:
        return f"{self.name} ({self.kind})"


class Transaction(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='transactions')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.now)
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'date']),
            models.Index(fields=['user', 'category', 'date']),
        ]
        ordering = ['-date', '-id']

    def clean(self):
        if self.amount <= 0:
            raise ValidationError({'amount': 'Amount must be positive.'})
        if self.category and self.category.user_id != self.user_id:
            raise ValidationError({'category': 'Category does not belong to user.'})

    @property
    def kind(self):
        return self.category.kind

    def __str__(self) -> str:
        sign = '+' if self.kind == Category.INCOME else '-'
        return f"{self.date} {sign}{self.amount} {self.category.name}"


class Budget(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='budgets')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='budgets')
    # month stores the first day of the month
    month = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('user', 'category', 'month'),)
        indexes = [
            models.Index(fields=['user', 'month']),
            models.Index(fields=['user', 'category', 'month']),
        ]
        ordering = ['-month', 'category__name']

    def clean(self):
        if self.amount <= 0:
            raise ValidationError({'amount': 'Budget amount must be positive.'})
        # normalize to first day of month
        if self.month:
            self.month = self.month.replace(day=1)
        if self.category and self.category.user_id != self.user_id:
            raise ValidationError({'category': 'Category does not belong to user.'})

    def __str__(self) -> str:
        ym = self.month.strftime('%Y-%m') if isinstance(self.month, date) else str(self.month)
        return f"{ym} - {self.category.name}: {self.amount}"
