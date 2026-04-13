from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def owner_required(view_func):
    """Strictly for Platform Owners (Superusers). Redirects others to their login portal."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('admin_panel:login')
        
        if not request.user.is_superuser:
            messages.error(request, "Access Denied: Owner credentials required for Admin Portal.")
            return redirect('admin_panel:login')
            
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def restaurant_required(view_func):
    """Strictly for Restaurant Staff. Redirects others to their login portal."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('restaurant:login')
        
        if not hasattr(request.user, 'restaurant'):
            messages.error(request, "Access Denied: Restaurant credentials required for this portal.")
            return redirect('restaurant:login')
            
        return view_func(request, *args, **kwargs)
    return _wrapped_view
