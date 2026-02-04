"""
URL configuration for GetYourGuide Clone project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.tours.urls', namespace='tours')),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('bookings/', include('apps.bookings.urls', namespace='bookings')),
    
    # Robots.txt
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type='text/plain')),
    
    # Sitemap
    path('sitemap.xml', TemplateView.as_view(template_name='sitemap.xml', content_type='application/xml')),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    # Debug toolbar (optional)
    # urlpatterns = [path('__debug__/', include('debug_toolbar.urls'))] + urlpatterns
