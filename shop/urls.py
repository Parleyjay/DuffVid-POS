from django.urls import path
from . import views

urlpatterns = [
    # Inventory & POS
    path('', views.home, name="home"),
    path('add-to-cart/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('adjust-cart/<int:pk>/<str:action>/', views.adjust_cart, name='adjust_cart'),
    path('remove-from-cart/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('clear-cart/', views.clear_cart, name='clear_cart'),
    path('checkout/', views.checkout, name='checkout'),

    # Management
    path('add_category/', views.add_category, name='add_category'),
    path('add_product/', views.add_product, name='add_product'),
    path('edit-product/<int:pk>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:pk>/', views.delete_product, name='delete_product'),
    path('restock/', views.restock_inventory, name='restock_inventory'),
    path('add-user/', views.add_user, name='add_user'),

    # Reporting
    path('dashboard/', views.dashboard, name='dashboard'),
    path('low-stock/', views.low_stock_report, name='low_stock'),
    path('daily-report/', views.daily_report, name='daily_report'),
]