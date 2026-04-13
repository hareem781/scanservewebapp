"""
URL configuration for qr_ordering_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

from core.views import home_redirect_view

from django.contrib.auth.views import LogoutView

urlpatterns = [
    # 1. ADMIN PANEL (Antigravity SaaS Hub)
    path('admin/', include('admin_panel.urls')),
    
    # 2. RESTAURANT PANEL (Merchant Dashboard)
    path('restaurant/', include('restaurant.urls')),
    
    # 3. CUSTOMER MENU (Public QR Menu)
    path('c/', include('customer.urls')),
    
    # SYSTEM & AUTH
    path('django-admin/', admin.site.urls),
    path('dashboard/', home_redirect_view, name='dashboard_base'),
    path('api/', include('api.urls')),
    path('', RedirectView.as_view(url='/dashboard/')),
] + static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0]) + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
