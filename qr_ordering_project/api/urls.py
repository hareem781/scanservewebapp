from django.urls import path
from . import views

urlpatterns = [
    path('menu/<int:restaurant_id>/', views.get_menu, name='get_menu'),
    path('order/', views.place_order, name='place_order'),
    path('order/<int:order_id>/', views.get_order_status, name='get_order_status'),
    path('call_waiter/', views.call_waiter, name='call_waiter'),
    path('waiter-call/<int:pk>/resolve/', views.resolve_waiter_call, name='resolve_waiter_call'),
    path('order/<int:order_id>/status/', views.update_order_status, name='update_order_status'),
    path('notifications/', views.get_notifications, name='get_notifications'),
]
