# ============================================
# Менеджер кастомной модели пользователя
# ============================================
# Custom user model manager
# ============================================
from typing import TYPE_CHECKING, Any

from django.contrib.auth.models import BaseUserManager

# ============================================
# Решение проблемы циклического импорта
# ============================================
# Solving the circular import problem
# ============================================
if TYPE_CHECKING:
    from .models import CustomUser


# ============================================
# Кастомный менеджер пользователей
# ============================================
# Custom user manager
# ============================================
class CustomUserManager(BaseUserManager["CustomUser"]):
    """
    Кастомный менеджер для модели CustomUser.
    Custom manager for the CustomUser model.
    """

    # ============================================
    # Создание обычного пользователя
    # ============================================
    # Creating a regular user
    # ============================================
    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> "CustomUser":
        """
        Создание и сохранение обычного пользователя с email.
        Create and save a regular user with an email.
        """
        if not email:
            raise ValueError("Email обязателен / Email is required")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    # ============================================
    # Создание суперпользователя
    # ============================================
    # Creating a superuser
    # ============================================
    def create_superuser(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> "CustomUser":
        """
        Создание и сохранение суперпользователя.
        Create and save a superuser.
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role", "admin")

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Суперпользователь должен иметь is_staff=True")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Суперпользователь должен иметь is_superuser=True")

        return self.create_user(email, password, **extra_fields)
