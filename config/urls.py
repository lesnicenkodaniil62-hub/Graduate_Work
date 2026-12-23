"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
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
# ============================================
# Корневые маршруты (URLs) проекта
# ============================================
# Root URL routes of the project
# ============================================
from typing import Union

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import URLPattern, URLResolver, include, path

# ============================================
# Тип для списка маршрутов (поддерживает оба типа паттернов)
# ============================================
# Type for the routes list (supports both pattern types)
# ============================================
URLType = Union[URLPattern, URLResolver]

# ============================================
# Список корневых маршрутов
# ============================================
# List of root routes
# ============================================
urlpatterns: list[URLType] = [
    # Админ-панель Django / Django admin panel
    path("admin/", admin.site.urls),
    # Маршруты приложения core / Core application routes
    path("", include("apps.core.urls")),
    # Маршруты приложения users / Users application routes
    path("users/", include("apps.users.urls")),
    # Маршруты приложения bookings / Bookings application routes
    path("bookings/", include("apps.bookings.urls")),
]

# ============================================
# Подключение статических и медиа файлов в режиме разработки
# ============================================
# Serving static and media files in development mode
# ============================================
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
