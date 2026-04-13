from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from core.decorators import restaurant_required
from django.contrib import messages
from core.models import Restaurant, Order, Table, Category, MenuItem, WaiterRequest, Notification
from django.core.exceptions import ObjectDoesNotExist
from .forms import CategoryForm, MenuItemForm
from django.utils import timezone
from django.db.models import Sum

from django.contrib.auth import views as auth_views

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie

@method_decorator(ensure_csrf_cookie, name='dispatch')
class RestaurantLoginView(auth_views.LoginView):
    template_name = 'restaurant/login.html'
    redirect_authenticated_user = False # We handle this manually in dispatch
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and hasattr(request.user, 'restaurant'):
            return redirect('restaurant:dashboard')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        user = form.get_user()
        # Admins are NOT allowed here, only staff with a linked restaurant
        if user.is_superuser or not hasattr(user, 'restaurant'):
            form.add_error(None, "You are not authorized for Restaurant Portal")
            return self.form_invalid(form)
        return super().form_valid(form)

def get_user_restaurant(user):
    restaurant, created = Restaurant.objects.get_or_create(
        user=user,
        defaults={'name': f"{user.username}'s Restaurant"}
    )
    return restaurant

@restaurant_required
def dashboard_view(request):
    restaurant = get_user_restaurant(request.user)
    active_orders = Order.objects.filter(restaurant=restaurant).exclude(status='Completed').prefetch_related('items__item', 'table').order_by('-created_at')
    history_orders = Order.objects.filter(restaurant=restaurant, status='Completed').prefetch_related('items__item', 'table').order_by('-created_at')[:50]
    active_requests = WaiterRequest.objects.filter(restaurant=restaurant, status='Pending').order_by('-timestamp')
    
    # Analytics
    today = timezone.now().date()
    today_orders_qs = Order.objects.filter(restaurant=restaurant, created_at__date=today)
    today_revenue = today_orders_qs.aggregate(Sum('total_price'))['total_price__sum'] or 0
    today_count = today_orders_qs.count()
    
    return render(request, 'restaurant/dashboard.html', {
        'restaurant': restaurant,
        'active_orders': active_orders,
        'history_orders': history_orders,
        'active_requests': active_requests,
        'today_revenue': today_revenue,
        'today_count': today_count,
        'active_nav': 'dashboard',
    })

@restaurant_required
def table_list(request):
    restaurant = get_user_restaurant(request.user)
    tables = Table.objects.filter(restaurant=restaurant).order_by('number')
    
    if request.method == 'POST':
        number = request.POST.get('number')
        label = request.POST.get('label')
        
        if number:
            if Table.objects.filter(restaurant=restaurant, number=number).exists():
                messages.error(request, f"Table {number} already exists.")
            else:
                Table.objects.create(restaurant=restaurant, number=number, label=label)
                messages.success(request, f"Table {number} added successfully.")
            return redirect('restaurant:table_list')

    return render(request, 'restaurant/tables.html', {
        'restaurant': restaurant,
        'tables': tables,
        'active_nav': 'tables',
    })

@restaurant_required
def table_delete(request, pk):
    restaurant = get_user_restaurant(request.user)
    table = get_object_or_404(Table, pk=pk, restaurant=restaurant)
    if request.method == 'POST':
        table.delete()
        messages.success(request, f"Table {table.number} deleted successfully.")
        return redirect('restaurant:table_list')
    return render(request, 'restaurant/table_confirm_delete.html', {'table': table})

@restaurant_required
def menu_list(request):
    restaurant = get_user_restaurant(request.user)
    categories = Category.objects.filter(restaurant=restaurant).prefetch_related('items')
    
    if request.method == 'POST' and 'add_category' in request.POST:
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.restaurant = restaurant
            category.save()
            messages.success(request, f"Category '{category.name}' added.")
            return redirect('restaurant:menu_list')
            
    cat_form = CategoryForm()
    item_form = MenuItemForm(restaurant=restaurant)
    
    return render(request, 'restaurant/menu.html', {
        'restaurant': restaurant,
        'categories': categories,
        'cat_form': cat_form,
        'item_form': item_form,
        'active_nav': 'menu',
    })

@restaurant_required
def category_edit(request, pk):
    restaurant = get_user_restaurant(request.user)
    category = get_object_or_404(Category, pk=pk, restaurant=restaurant)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f"Category '{category.name}' updated.")
            return redirect('restaurant:menu_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'restaurant/category_form.html', {'form': form, 'category': category})

@restaurant_required
def category_delete(request, pk):
    restaurant = get_user_restaurant(request.user)
    category = get_object_or_404(Category, pk=pk, restaurant=restaurant)
    if request.method == 'POST':
        category.delete()
        messages.success(request, f"Category '{category.name}' deleted.")
        return redirect('restaurant:menu_list')
    return render(request, 'restaurant/confirm_delete.html', {'obj': category, 'type': 'Category'})

@restaurant_required
def item_add(request):
    restaurant = get_user_restaurant(request.user)
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES, restaurant=restaurant)
        if form.is_valid():
            form.save()
            messages.success(request, "Menu item added successfully.")
            return redirect('restaurant:menu_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"Error in {field}: {error}")
    return redirect('restaurant:menu_list')

@restaurant_required
def item_edit(request, pk):
    restaurant = get_user_restaurant(request.user)
    item = get_object_or_404(MenuItem, pk=pk, category__restaurant=restaurant)
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES, instance=item, restaurant=restaurant)
        if form.is_valid():
            form.save()
            messages.success(request, f"Item '{item.name}' updated.")
            return redirect('restaurant:menu_list')
    else:
        form = MenuItemForm(instance=item, restaurant=restaurant)
    return render(request, 'restaurant/item_form.html', {'form': form, 'item': item})

@restaurant_required
def item_delete(request, pk):
    restaurant = get_user_restaurant(request.user)
    item = get_object_or_404(MenuItem, pk=pk, category__restaurant=restaurant)
    if request.method == 'POST':
        item.delete()
        messages.success(request, f"Item '{item.name}' deleted.")
        return redirect('restaurant:menu_list')
    return render(request, 'restaurant/confirm_delete.html', {'obj': item, 'type': 'Menu Item'})

@restaurant_required
def order_history(request):
    restaurant = get_user_restaurant(request.user)
    status_filter = request.GET.get('status', '')
    orders = Order.objects.filter(restaurant=restaurant).select_related('table').prefetch_related('items__item').order_by('-created_at')
    
    if status_filter:
        orders = orders.filter(status=status_filter)
        
    return render(request, 'restaurant/order_history.html', {
        'restaurant': restaurant,
        'orders': orders,
        'status_filter': status_filter,
        'active_nav': 'history',
    })

@restaurant_required
def notifications_view(request):
    restaurant = get_user_restaurant(request.user)
    notifications = Notification.objects.filter(restaurant=restaurant).order_by('-created_at')
    
    return render(request, 'restaurant/notifications.html', {
        'restaurant': restaurant,
        'notifications': notifications,
        'active_nav': 'notifications',
    })


