# ============================================
# Маршруты (URLs) приложения core
# ============================================
# URL routes for the core application
# ============================================
from django.urls import path

from .views import AboutView, IndexView

# ============================================
# Пространство имён для URL приложения
# ============================================
# Namespace for the application URLs
# ============================================
app_name = "core"

# ============================================
# Список маршрутов
# ============================================
# List of routes
# ============================================
urlpatterns = [
    # Главная страница / Home page
    path("", IndexView.as_view(), name="index"),
    # Страница "О ресторане" / "About" page
    path("about/", AboutView.as_view(), name="about"),
]
