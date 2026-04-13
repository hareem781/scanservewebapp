from django.contrib.auth import logout
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.middleware.csrf import rotate_token

class RobustLogoutView(View):
    """
    A robust logout view that handles both GET and POST requests.
    This prevents 403 CSRF errors in multi-portal applications where
    session state might become stale or logout is triggered via GET.
    """
    
    def handle_logout(self, request):
        # Determine the redirect target before logging out
        redirect_url = reverse('restaurant:login')
        
        if '/admin/' in request.path:
            redirect_url = reverse('admin_panel:login')
            
        logout(request)
        
        # Explicitly trigger CSRF token generation to ensure a fresh cookie is set in the redirect response
        from django.middleware.csrf import get_token
        get_token(request)
        
        return redirect(redirect_url)

    def get(self, request, *args, **kwargs):
        return self.handle_logout(request)

    def post(self, request, *args, **kwargs):
        return self.handle_logout(request)

    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)
