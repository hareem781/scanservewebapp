from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def home_redirect_view(request):
    if not request.user.is_authenticated:
        return redirect('restaurant:login')
    # Strictly for Platform Owners (Superadmins)
    if request.user.is_superuser:
        return redirect('admin_panel:dashboard')
    
    # Strictly for Restaurant Staff
    if hasattr(request.user, 'restaurant'):
        return redirect('restaurant:dashboard')
        
    # Standard user fallback: Try to redirect to first available restaurant menu
    from core.models import Restaurant
    first_restaurant = Restaurant.objects.order_by('id').first()
    
    if first_restaurant:
        messages.info(request, f"Welcome to {first_restaurant.name}!")
        return redirect('customer:menu', restaurant_id=first_restaurant.id, table_number=1)
    
    messages.warning(request, "Welcome! No active restaurants found on the platform yet.")
    return redirect('logout') 

