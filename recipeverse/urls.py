from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django Admin Panel - Use this to manage ingredients and public posts
    path('admin/', admin.site.urls),
    
    # Unified App Routes
    # Handles Auth, Search, Cookbook, CookWorld, and Public Profiles
    path('', include('users.urls')), 
]

# --- MEDIA & STATIC CONFIGURATION ---
# This configuration is essential for an MCA main project to ensure
# that the server serves user-uploaded content (Images/Videos) locally.
if settings.DEBUG:
    # 1. User Uploads (Media):
    # Handles recipe images and video tutorials uploaded via create_recipe.html
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    # 2. Static Assets:
    # Handles CSS, JavaScript, and your logo (hero.png)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)