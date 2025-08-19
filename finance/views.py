from datetime import datetime
from calendar import monthrange
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404, redirect, render

from .models import Category, Transaction, Budget

from django.db import models

@login_required
def dashboard(request):
    # Determine current month
    month_str = request.GET.get('month')
    today = datetime.today()
    if month_str:
        target = datetime.strptime(month_str + '-01', '%Y-%m-%d')
    else:
        target = datetime(today.year, today.month, 1)

    start_date = target.date()
    last_day = monthrange(target.year, target.month)[1]
    end_date = start_date.replace(day=last_day)

    qs = (Transaction.objects
          .filter(user=request.user, date__range=(start_date, end_date))
          .select_related('category'))

    totals = qs.aggregate(
        income=Sum('amount', filter=models.Q(category__kind=Category.INCOME)) or 0,
        expense=Sum('amount', filter=models.Q(category__kind=Category.EXPENSE)) or 0,
    )

    # Compute net in Python to avoid complex template math
    income = totals.get('income') or Decimal('0')
    expense = totals.get('expense') or Decimal('0')
    net = income - expense

    by_category = (qs.values('category__name', 'category__kind')
                     .annotate(total=Sum('amount'))
                     .order_by('-total'))

    # Budget progress for the month
    budgets = (Budget.objects
               .filter(user=request.user, month=start_date)
               .select_related('category'))

    spent_by_cat = {b['category']: b['total'] for b in (
        qs.values('category').annotate(total=Sum('amount')).order_by()
    )}

    progress = []
    for b in budgets:
        spent = spent_by_cat.get(b.category_id, 0) if b.category.kind == Category.EXPENSE else 0
        percent = float(spent / b.amount) * 100 if b.amount else 0
        progress.append({
            'category': b.category.name,
            'amount': float(b.amount),
            'spent': float(spent),
            'percent': round(percent, 2),
            'exceeded': spent > b.amount,
        })

    context = {
        'month': start_date,
        'totals': totals,
        'net': net,
        'by_category': by_category,
        'progress': progress,
    }
    return render(request, 'finance/dashboard.html', context)


@login_required
def transactions_list(request):
    qs = Transaction.objects.filter(user=request.user).select_related('category')
    # Filters
    start = request.GET.get('start')
    end = request.GET.get('end')
    category_id = request.GET.get('category')
    search = request.GET.get('search')

    if start:
        qs = qs.filter(date__gte=start)
    if end:
        qs = qs.filter(date__lte=end)
    if category_id:
        qs = qs.filter(category_id=category_id)
    if search:
        qs = qs.filter(description__icontains=search)

    categories = Category.objects.filter(user=request.user).order_by('name')

    return render(request, 'finance/transactions_list.html', {
        'transactions': qs[:200],
        'categories': categories,
    })


@login_required
def transaction_create(request):
    categories = Category.objects.filter(user=request.user)
    if request.method == 'POST':
        category_id = request.POST.get('category')
        amount = request.POST.get('amount')
        date_val = request.POST.get('date')
        description = request.POST.get('description') or ''
        if category_id and amount and date_val:
            obj = Transaction(
                user=request.user,
                category=get_object_or_404(Category, id=category_id, user=request.user),
                amount=amount,
                date=date_val,
                description=description,
            )
            obj.full_clean()
            obj.save()
            return redirect('transactions')
    return render(request, 'finance/transaction_form.html', {'categories': categories})


@login_required
def transaction_update(request, pk):
    tx = get_object_or_404(Transaction, id=pk, user=request.user)
    categories = Category.objects.filter(user=request.user)
    if request.method == 'POST':
        category_id = request.POST.get('category')
        amount = request.POST.get('amount')
        date_val = request.POST.get('date')
        description = request.POST.get('description') or ''
        if category_id and amount and date_val:
            tx.category = get_object_or_404(Category, id=category_id, user=request.user)
            tx.amount = amount
            tx.date = date_val
            tx.description = description
            tx.full_clean()
            tx.save()
            return redirect('transactions')
    return render(request, 'finance/transaction_form.html', {'categories': categories, 'tx': tx})


@login_required
def transaction_delete(request, pk):
    tx = get_object_or_404(Transaction, id=pk, user=request.user)
    if request.method == 'POST':
        tx.delete()
        return redirect('transactions')
    return render(request, 'finance/confirm_delete.html', {'object': tx})


@login_required
def budgets_list(request):
    budgets = Budget.objects.filter(user=request.user).select_related('category').order_by('-month')
    categories = Category.objects.filter(user=request.user, kind=Category.EXPENSE)
    return render(request, 'finance/budgets_list.html', {'budgets': budgets, 'categories': categories})


@login_required
def budget_create(request):
    categories = Category.objects.filter(user=request.user, kind=Category.EXPENSE)
    
    if request.method == 'POST':
        # If there are no categories, redirect to category creation
        if not categories.exists():
            messages.info(request, 'Please create an expense category first.')
            return redirect('category_create')
            
        category_id = request.POST.get('category')
        month = request.POST.get('month')
        amount = request.POST.get('amount')
        
        if category_id and month and amount:
            try:
                obj = Budget(
                    user=request.user,
                    category=get_object_or_404(Category, id=category_id, user=request.user),
                    month=month + '-01',
                    amount=amount,
                )
                obj.full_clean()
                obj.save()
                messages.success(request, 'Budget created successfully!')
                return redirect('budgets')
            except ValidationError as e:
                messages.error(request, f'Error creating budget: {e}')
    
    return render(request, 'finance/budget_form.html', {
        'categories': categories,
        'budget': None
    })


@login_required
def budget_update(request, pk):
    b = get_object_or_404(Budget, id=pk, user=request.user)
    categories = Category.objects.filter(user=request.user, kind=Category.EXPENSE)
    if request.method == 'POST':
        category_id = request.POST.get('category')
        month = request.POST.get('month')
        amount = request.POST.get('amount')
        if category_id and month and amount:
            b.category = get_object_or_404(Category, id=category_id, user=request.user)
            b.month = month + '-01'
            b.amount = amount
            b.full_clean()
            b.save()
            return redirect('budgets')
    return render(request, 'finance/budget_form.html', {'categories': categories, 'budget': b})


@login_required
def categories_list(request):
    categories = Category.objects.filter(user=request.user).order_by('kind', 'name')
    return render(request, 'finance/categories_list.html', {'categories': categories})


@login_required
def category_create(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        kind = request.POST.get('kind')
        if name and kind in (Category.INCOME, Category.EXPENSE):
            Category.objects.create(user=request.user, name=name, kind=kind)
            return redirect('categories')
    return render(request, 'finance/category_form.html')


@login_required
def category_update(request, pk):
    cat = get_object_or_404(Category, id=pk, user=request.user)
    if request.method == 'POST':
        name = request.POST.get('name')
        kind = request.POST.get('kind')
        if name and kind in (Category.INCOME, Category.EXPENSE):
            cat.name = name
            cat.kind = kind
            cat.full_clean()
            cat.save()
            return redirect('categories')
    return render(request, 'finance/category_form.html', {'category': cat})


@login_required
def category_delete(request, pk):
    cat = get_object_or_404(Category, id=pk, user=request.user)
    if request.method == 'POST':
        cat.delete()
        return redirect('categories')
    return render(request, 'finance/confirm_delete.html', {'object': cat})
