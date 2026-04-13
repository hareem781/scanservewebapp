from rest_framework import serializers
from core.models import Restaurant, Table, Category, MenuItem, Order, OrderItem, WaiterRequest, Notification

class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = '__all__'

class CategorySerializer(serializers.ModelSerializer):
    items = MenuItemSerializer(many=True, read_only=True)
    class Meta:
        model = Category
        fields = ['id', 'name', 'sort_order', 'items']

class RestaurantMenuSerializer(serializers.ModelSerializer):
    categories = CategorySerializer(many=True, read_only=True)
    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'description', 'logo', 'categories']

class OrderItemSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='item.name', read_only=True)
    class Meta:
        model = OrderItem
        fields = ['id', 'item', 'item_name', 'quantity', 'notes']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    table_number = serializers.IntegerField(source='table.number', read_only=True)
    
    class Meta:
        model = Order
        fields = ['id', 'restaurant', 'table', 'table_number', 'status', 'is_paid', 'total_price', 'created_at', 'items']
        read_only_fields = ['status', 'created_at']

class WaiterRequestSerializer(serializers.ModelSerializer):
    table_number = serializers.IntegerField(source='table.number', read_only=True)
    class Meta:
        model = WaiterRequest
        fields = ['id', 'restaurant', 'table', 'table_number', 'status', 'timestamp']

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
