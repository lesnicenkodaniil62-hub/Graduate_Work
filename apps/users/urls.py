# ============================================
# Маршруты (URLs) приложения users
# ============================================
# URL routes for the users application
# ============================================
from django.urls import path

from .views import UserProfileEditView, UserProfileView, UserRegistrationView, user_login_view, user_logout_view

# ============================================
# Пространство имён для URL приложения
# ============================================
# Namespace for the application URLs
# ============================================
app_name = "users"

# ============================================
# Список маршрутов
# ============================================
# List of routes
# ============================================
urlpatterns = [
    # Регистрация / Registration
    path("register/", UserRegistrationView.as_view(), name="register"),
    # Вход / Login
    path("login/", user_login_view, name="login"),
    # Выход / Logout
    path("logout/", user_logout_view, name="logout"),
    # Личный кабинет / Profile
    path("profile/", UserProfileView.as_view(), name="profile"),
    # Редактирование профиля / Profile edit
    path("profile/edit/", UserProfileEditView.as_view(), name="profile_edit"),
]
