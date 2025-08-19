from datetime import datetime

from django.db.models import Sum, Q
from rest_framework import viewsets, permissions, routers
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Transaction, Budget
from .serializers import CategorySerializer, TransactionSerializer, BudgetSerializer


class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return getattr(obj, 'user_id', None) == request.user.id


class BaseOwnedViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CategoryViewSet(BaseOwnedViewSet):
    serializer_class = CategorySerializer
    queryset = Category.objects.all().order_by('kind', 'name')
    filterset_fields = ['kind']
    search_fields = ['name']


class TransactionViewSet(BaseOwnedViewSet):
    serializer_class = TransactionSerializer
    queryset = Transaction.objects.select_related('category').all()
    filterset_fields = ['category']
    search_fields = ['description']
    ordering_fields = ['date', 'amount']

    def get_queryset(self):
        qs = super().get_queryset()
        start = self.request.query_params.get('start')
        end = self.request.query_params.get('end')
        if start:
            qs = qs.filter(date__gte=start)
        if end:
            qs = qs.filter(date__lte=end)
        return qs


class BudgetViewSet(BaseOwnedViewSet):
    serializer_class = BudgetSerializer
    queryset = Budget.objects.select_related('category').all()
    filterset_fields = ['category', 'month']


class SummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        month = request.query_params.get('month')
        if month:
            year, mon = map(int, month.split('-'))
            start = datetime(year, mon, 1).date()
        else:
            today = datetime.today()
            start = datetime(today.year, today.month, 1).date()
        end = start.replace(day=28)
        while True:
            try:
                end = end.replace(day=end.day + 1)
            except ValueError:
                break
        end = end.replace(day=end.day - 1)

        qs = Transaction.objects.filter(user=request.user, date__range=(start, end))
        income = qs.filter(category__kind=Category.INCOME).aggregate(total=Sum('amount'))['total'] or 0
        expense = qs.filter(category__kind=Category.EXPENSE).aggregate(total=Sum('amount'))['total'] or 0

        by_category = (qs.values('category__id', 'category__name')
                         .annotate(total=Sum('amount'))
                         .order_by('-total'))

        budgets = Budget.objects.filter(user=request.user, month=start).select_related('category')
        spent = {row['category']: row['total'] for row in (
            qs.filter(category__kind=Category.EXPENSE).values('category').annotate(total=Sum('amount'))
        )}
        budget_status = []
        for b in budgets:
            s = spent.get(b.category_id, 0)
            percent = float(s / b.amount) * 100 if b.amount else 0
            budget_status.append({
                'category_id': b.category_id,
                'category': b.category.name,
                'budget': float(b.amount),
                'spent': float(s),
                'percent': round(percent, 2),
                'exceeded': s > b.amount,
            })

        return Response({
            'month': start.strftime('%Y-%m'),
            'income_total': float(income),
            'expense_total': float(expense),
            'net': float(income - expense),
            'by_category': list(by_category),
            'budget_status': budget_status,
        })


router = routers.DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'transactions', TransactionViewSet, basename='transaction')
router.register(r'budgets', BudgetViewSet, basename='budget')
