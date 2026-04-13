from django.urls import path
from . import views

app_name = 'customer'
urlpatterns = [
    # qr code directs to this
    path('<int:restaurant_id>/<int:table_number>/', views.menu_view, name='menu'),
]
