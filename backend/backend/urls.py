"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.http import FileResponse
from django.views.generic import TemplateView
import os

def serve_frontend(request, filename='index.html'):
    """Serve frontend HTML files"""
    frontend_path = os.path.join(settings.BASE_DIR.parent, filename)
    if os.path.exists(frontend_path):
        response = FileResponse(open(frontend_path, 'rb'), content_type='text/html')
        response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response['Pragma'] = 'no-cache'
        response['Expires'] = '0'
        return response
    return FileResponse(open(os.path.join(settings.BASE_DIR.parent, 'index.html'), 'rb'), content_type='text/html')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('guns.urls')),
    path('', serve_frontend, {'filename': 'index.html'}, name='home'),
    path('index.html', serve_frontend, {'filename': 'index.html'}, name='index'),
    path('gun.html', serve_frontend, {'filename': 'gun.html'}, name='gun'),
    path('style.css', lambda r: FileResponse(open(os.path.join(settings.BASE_DIR.parent, 'style.css'), 'rb'), content_type='text/css'), name='style'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
