from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from core.decorators import owner_required
from django.contrib import messages
from core.models import Restaurant, Order, Table
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .forms import RestaurantForm, ThemeForm

from django.contrib.auth import views as auth_views

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie

@method_decorator(ensure_csrf_cookie, name='dispatch')
class AdminLoginView(auth_views.LoginView):
    template_name = 'admin_panel/login.html'
    redirect_authenticated_user = False # We handle this manually in dispatch
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            return redirect('admin_panel:dashboard')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        user = form.get_user()
        if not user.is_superuser:
            form.add_error(None, "You are not authorized for Admin Portal")
            return self.form_invalid(form)
        return super().form_valid(form)

@owner_required
def admin_dashboard(request):
    # KPIs
    total_restaurants = Restaurant.objects.count()
    total_orders = Order.objects.count()
    completed_orders = Order.objects.filter(status='Completed')
    total_revenue = completed_orders.aggregate(Sum('total_price'))['total_price__sum'] or 0.00
    total_revenue = float(total_revenue) # Ensure JSON serializable for charts later
    
    # Recent Orders
    recent_orders = Order.objects.select_related('restaurant', 'table').order_by('-created_at')[:10]
    
    # Chart Data (Last 7 Days)
    today = timezone.localtime(timezone.now()).replace(hour=0, minute=0, second=0, microsecond=0)
    chart_labels = []
    chart_revenue = []
    chart_orders = []
    
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_end = day + timedelta(days=1)
        
        day_orders = Order.objects.filter(created_at__range=(day, day_end))
        day_revenue = day_orders.filter(status='Completed').aggregate(Sum('total_price'))['total_price__sum'] or 0
        
        chart_labels.append(day.strftime('%b %d'))
        chart_revenue.append(float(day_revenue))
        chart_orders.append(day_orders.count())
        
    return render(request, 'admin_panel/dashboard.html', {
        'total_restaurants': total_restaurants,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'chart_labels': chart_labels,
        'chart_revenue': chart_revenue,
        'chart_orders': chart_orders,
        'active_nav': 'dashboard'
    })

@owner_required
def restaurant_list(request):
    query = request.GET.get('q', '')
    restaurants = Restaurant.objects.annotate(
        order_count=Count('orders'),
        revenue=Sum('orders__total_price', filter=Q(orders__status='Completed'))
    ).filter(Q(name__icontains=query) | Q(address__icontains=query)).order_by('name')
    
    return render(request, 'admin_panel/restaurants.html', {
        'restaurants': restaurants,
        'query': query,
        'active_nav': 'restaurants'
    })

@owner_required
def restaurant_create(request):
    if request.method == 'POST':
        form = RestaurantForm(request.POST, request.FILES)
        if form.is_valid():
            restaurant = form.save()
            messages.success(request, f"Restaurant '{restaurant.name}' created and linked to user '{restaurant.user.username}' successfully.")
            return redirect('admin_panel:restaurant_list')
    else:
        form = RestaurantForm()
    return render(request, 'admin_panel/restaurant_form.html', {'form': form, 'title': 'Add New Restaurant'})

@owner_required
def restaurant_edit(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    if request.method == 'POST':
        form = RestaurantForm(request.POST, request.FILES, instance=restaurant)
        if form.is_valid():
            form.save()
            messages.success(request, "Restaurant updated successfully.")
            return redirect('admin_panel:restaurant_list')
    else:
        form = RestaurantForm(instance=restaurant)
    return render(request, 'admin_panel/restaurant_form.html', {'form': form, 'title': 'Edit Restaurant'})

@owner_required
def restaurant_delete(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    if request.method == 'POST':
        restaurant.delete()
        messages.success(request, "Restaurant deleted successfully.")
        return redirect('admin_panel:restaurant_list')
    return render(request, 'admin_panel/confirm_delete.html', {'obj': restaurant})

@owner_required
def order_list(request):
    status_filter = request.GET.get('status', '')
    rest_filter = request.GET.get('restaurant', '')
    
    orders = Order.objects.select_related('restaurant', 'table').order_by('-created_at')
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    if rest_filter:
        orders = orders.filter(restaurant_id=rest_filter)
    
    restaurants = Restaurant.objects.all()
    
    return render(request, 'admin_panel/orders.html', {
        'orders': orders,
        'restaurants': restaurants,
        'status_filter': status_filter,
        'rest_filter': rest_filter,
        'active_nav': 'orders'
    })

@owner_required
def table_list(request):
    tables = Table.objects.select_related('restaurant').all().order_by('restaurant__name', 'number')
    restaurants = Restaurant.objects.all()
    
    if request.method == 'POST':
        restaurant_id = request.POST.get('restaurant_id')
        number = request.POST.get('number')
        label = request.POST.get('label')
        
        if restaurant_id and number:
            restaurant = get_object_or_404(Restaurant, id=restaurant_id)
            Table.objects.create(restaurant=restaurant, number=number, label=label)
            messages.success(request, f"Table {number} added to {restaurant.name}.")
            return redirect('admin_panel:table_list')

    return render(request, 'admin_panel/tables.html', {
        'tables': tables,
        'restaurants': restaurants,
        'active_nav': 'tables'
    })

@owner_required
def table_delete(request, pk):
    table = get_object_or_404(Table, pk=pk)
    if request.method == 'POST':
        table.delete()
        messages.success(request, "Table deleted successfully.")
        return redirect('admin_panel:table_list')
    return render(request, 'admin_panel/confirm_delete.html', {'obj': table})

@owner_required
def analytics_view(request):
    # Dummy analytics placeholder with same SaaS look
    return render(request, 'admin_panel/analytics.html', {'active_nav': 'analytics'})

@owner_required
def settings_view(request):
    return render(request, 'admin_panel/settings.html', {'active_nav': 'settings'})

@owner_required
def restaurant_detail(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    tables = Table.objects.filter(restaurant=restaurant).order_by('number')
    
    # Time ranges for analytics
    now = timezone.localtime(timezone.now())
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    year_start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    
    # Annotate tables with order counts
    # We can't easily do multiple time-range annotations in one queryset efficiently with basic Django without subqueries or multiple annotations
    # For a few tables per restaurant, loop is fine, but let's try to be efficient
    
    table_stats = []
    for table in tables:
        orders = Order.objects.filter(table=table)
        stats = {
            'instance': table,
            'daily': orders.filter(created_at__gte=today_start).count(),
            'monthly': orders.filter(created_at__gte=month_start).count(),
            'yearly': orders.filter(created_at__gte=year_start).count(),
            'total': orders.count(),
        }
        table_stats.append(stats)
        
    return render(request, 'admin_panel/restaurant_detail.html', {
        'restaurant': restaurant,
        'table_stats': table_stats,
        'active_nav': 'restaurants'
    })

@owner_required
def table_analytics(request, res_pk, table_pk):
    restaurant = get_object_or_404(Restaurant, pk=res_pk)
    table = get_object_or_404(Table, pk=table_pk, restaurant=restaurant)
    
    # Time ranges for analytics
    now = timezone.localtime(timezone.now())
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    year_start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    six_months_ago = today_start - timedelta(days=180) # Rolling 6 months (approx)
    
    # Base QuerySet for this table
    base_orders = Order.objects.filter(table=table, restaurant=restaurant)
    completed_orders = base_orders.filter(status='Completed')
    
    # Order counts
    order_counts = {
        'daily': base_orders.filter(created_at__gte=today_start).count(),
        'monthly': base_orders.filter(created_at__gte=month_start).count(),
        'yearly': base_orders.filter(created_at__gte=year_start).count(),
        'six_months': base_orders.filter(created_at__gte=six_months_ago).count(),
        'total': base_orders.count()
    }
    
    # Revenue aggregation
    def get_revenue(qs):
        return qs.aggregate(Sum('total_price'))['total_price__sum'] or 0.00
    
    revenue_stats = {
        'daily': float(get_revenue(completed_orders.filter(created_at__gte=today_start))),
        'monthly': float(get_revenue(completed_orders.filter(created_at__gte=month_start))),
        'yearly': float(get_revenue(completed_orders.filter(created_at__gte=year_start))),
        'six_months': float(get_revenue(completed_orders.filter(created_at__gte=six_months_ago))),
        'total': float(get_revenue(completed_orders))
    }
    
    # Filtering logic for the order list
    period = request.GET.get('period', 'all')
    orders_list = base_orders.prefetch_related('items__item').order_by('-created_at')
    
    if period == 'daily':
        orders_list = orders_list.filter(created_at__gte=today_start)
        period_label = "Today's Orders"
    elif period == 'monthly':
        orders_list = orders_list.filter(created_at__gte=month_start)
        period_label = "This Month's Orders"
    elif period == 'yearly':
        orders_list = orders_list.filter(created_at__gte=year_start)
        period_label = "This Year's Orders"
    elif period == 'six_months':
        orders_list = orders_list.filter(created_at__gte=six_months_ago)
        period_label = "Last 6 Months Orders"
    else:
        period_label = "All Lifetime Orders"
        
    # Period-specific summary
    period_count = orders_list.count()
    period_revenue = float(get_revenue(orders_list.filter(status='Completed')))
    
    return render(request, 'admin_panel/table_analytics.html', {
        'restaurant': restaurant,
        'table': table,
        'order_counts': order_counts,
        'revenue_stats': revenue_stats,
        'orders_list': orders_list,
        'period': period,
        'period_label': period_label,
        'period_count': period_count,
        'period_revenue': period_revenue,
        'active_nav': 'restaurants'
    })

@owner_required
def theme_list(request):
    restaurants = Restaurant.objects.all().order_by('name')
    return render(request, 'admin_panel/themes.html', {
        'restaurants': restaurants,
        'active_nav': 'themes'
    })


@owner_required
def theme_update(request):
    if request.method == 'POST':
        restaurant_id = request.POST.get('restaurant_id')
        restaurant = get_object_or_404(Restaurant, id=restaurant_id)
        form = ThemeForm(request.POST, instance=restaurant)
        
        if form.is_valid():
            form.save()
            messages.success(request, f"Theme for '{restaurant.name}' updated successfully.")
        else:
            messages.error(request, "Failed to update theme. Please ensure all colors are in #RRGGBB format.")
            
        return redirect('admin_panel:theme_list')
    return redirect('admin_panel:theme_list')


