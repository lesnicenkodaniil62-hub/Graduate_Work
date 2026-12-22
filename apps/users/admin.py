# ============================================
# Регистрация моделей в админ-панели
# ============================================
# Registering models in the admin panel
# ============================================
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser


# ============================================
# Админ-класс для модели CustomUser
# ============================================
# Admin class for the CustomUser model
# ============================================
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """
    Настройки отображения кастомной модели пользователя в админ-панели.
    Settings for displaying the custom user model in the admin panel.
    """

    model = CustomUser  # type: ignore[assignment]
    list_display = ("email", "first_name", "last_name", "role", "is_active", "created_at")
    list_filter = ("role", "is_active", "is_staff", "created_at")
    search_fields = ("email", "first_name", "last_name", "phone")
    ordering = ("-created_at",)

    fieldsets = (
        ("Авторизация", {"fields": ("email", "password")}),
        ("Личная информация", {"fields": ("first_name", "last_name", "phone", "avatar", "role")}),
        ("Права доступа", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Важные даты", {"fields": ("last_login",)}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "first_name", "last_name", "phone", "role", "password1", "password2"),
            },
        ),
    )

    readonly_fields = ("created_at", "updated_at")
