from django.contrib import admin
from .models import Restaurant, Table, Category, MenuItem, Order, OrderItem, WaiterRequest

@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'user')

@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ('restaurant', 'number', 'label')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'sort_order')

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_available')
    list_filter = ('category__restaurant', 'is_available')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'restaurant', 'table', 'status', 'total_price', 'created_at')
    list_filter = ('status', 'restaurant')
    inlines = [OrderItemInline]

@admin.register(WaiterRequest)
class WaiterRequestAdmin(admin.ModelAdmin):
    list_display = ('restaurant', 'table', 'status', 'timestamp')
    list_filter = ('status', 'restaurant')
