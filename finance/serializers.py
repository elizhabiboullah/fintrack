from rest_framework import serializers

from .models import Category, Transaction, Budget


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "kind"]


class TransactionSerializer(serializers.ModelSerializer):
    kind = serializers.ReadOnlyField(source='category.kind')

    class Meta:
        model = Transaction
        fields = ["id", "category", "amount", "date", "description", "kind"]


class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Budget
        fields = ["id", "category", "month", "amount"]
