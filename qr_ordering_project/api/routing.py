from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/restaurant/(?P<restaurant_id>\w+)/$', consumers.RestaurantConsumer.as_asgi()),
    re_path(r'ws/admin/$', consumers.GlobalAdminConsumer.as_asgi()),
]
