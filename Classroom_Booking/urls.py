"""
URL configuration for Classroom_Booking project.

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
from core import approval_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # صفحة الأدمن المخصصة
    path('admin/approval-queue/', approval_views.approval_queue_view, name='approval_queue'),

    # لوحة الأدمن الأصلية
    path('admin/', admin.site.urls),

    path("admin/approval-queue/", approval_views.approval_queue_view, name="approval_queue"),
    path("", include(("core.urls", "core"), namespace="core")),
    

    # كل API تبع core
    path('api/', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
