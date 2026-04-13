from django.urls import path
from django.contrib.auth import views as auth_views
from core.logout_view import RobustLogoutView
from . import views

app_name = 'admin_panel'
urlpatterns = [
    path('login/', views.AdminLoginView.as_view(), name='login'),
    path('logout/', RobustLogoutView.as_view(), name='logout'),
    path('', views.admin_dashboard, name='dashboard'),
    path('restaurants/', views.restaurant_list, name='restaurant_list'),
    path('restaurants/add/', views.restaurant_create, name='restaurant_create'),
    path('restaurants/<int:pk>/', views.restaurant_detail, name='restaurant_detail'),
    path('restaurants/<int:res_pk>/tables/<int:table_pk>/analytics/', views.table_analytics, name='table_analytics'),
    path('restaurants/<int:pk>/edit/', views.restaurant_edit, name='restaurant_edit'),
    path('restaurants/<int:pk>/delete/', views.restaurant_delete, name='restaurant_delete'),
    path('tables/', views.table_list, name='table_list'),
    path('tables/<int:pk>/delete/', views.table_delete, name='table_delete'),
    path('orders/', views.order_list, name='order_list'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('themes/', views.theme_list, name='theme_list'),
    path('themes/update/', views.theme_update, name='theme_update'),
    path('settings/', views.settings_view, name='settings'),
]

