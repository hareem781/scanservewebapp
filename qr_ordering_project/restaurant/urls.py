from django.urls import path
from django.contrib.auth import views as auth_views
from core.logout_view import RobustLogoutView
from . import views

app_name = 'restaurant'
urlpatterns = [
    path('login/', views.RestaurantLoginView.as_view(), name='login'),
    path('logout/', RobustLogoutView.as_view(), name='logout'),
    path('', views.dashboard_view, name='dashboard'),
    path('tables/', views.table_list, name='table_list'),
    path('tables/delete/<int:pk>/', views.table_delete, name='table_delete'),
    
    # Menu Management
    path('menu/', views.menu_list, name='menu_list'),
    path('menu/category/edit/<int:pk>/', views.category_edit, name='category_edit'),
    path('menu/category/delete/<int:pk>/', views.category_delete, name='category_delete'),
    path('menu/item/add/', views.item_add, name='item_add'),
    path('menu/item/edit/<int:pk>/', views.item_edit, name='item_edit'),
    path('menu/item/delete/<int:pk>/', views.item_delete, name='item_delete'),
    
    # Order History
    path('order-history/', views.order_history, name='order_history'),
    
    # Notifications
    path('notifications/', views.notifications_view, name='notifications'),
    
    # Login/Logout handled by globally shared /accounts/ paths
]
