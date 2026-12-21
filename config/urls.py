# ============================================================
# TrainForge — Root URL Configuration
# ============================================================
# This file maps URLs to views across the whole project.
# Each URL pattern is prefixed to keep things organised.
# ============================================================

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [

    # Django admin panel — subscriptions managed here (Rubric 2.3)
    path('admin/', admin.site.urls),

    # All TrainForge app URLs are handled in core/urls.py
    path('', include('core.urls')),

    # Allauth URLs — handles Google OAuth and email auth
    path('accounts/', include('allauth.urls')),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom admin site branding
admin.site.site_header  = 'TrainForge Admin'
admin.site.site_title   = 'TrainForge'
admin.site.index_title  = 'Subscription Management'
