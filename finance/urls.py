from django.urls import path, include

from . import views
from .api import router as api_router, SummaryView

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    # Transactions
    path('transactions/', views.transactions_list, name='transactions'),
    path('transactions/new/', views.transaction_create, name='transaction_create'),
    path('transactions/<int:pk>/edit/', views.transaction_update, name='transaction_update'),
    path('transactions/<int:pk>/delete/', views.transaction_delete, name='transaction_delete'),

    # Budgets
    path('budgets/', views.budgets_list, name='budgets'),
    path('budgets/new/', views.budget_create, name='budget_create'),
    path('budgets/<int:pk>/edit/', views.budget_update, name='budget_update'),

    # Categories
    path('categories/', views.categories_list, name='categories'),
    path('categories/new/', views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_update, name='category_update'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),

    # API
    path('api/', include((api_router.urls, 'finance'), namespace='api')),
    path('api/summary/', SummaryView.as_view(), name='api-summary'),
]
