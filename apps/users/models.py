# ============================================
# Модели приложения users
# ============================================
# Models of the users application
# ============================================
from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import CustomUserManager


# ============================================
# Выбор ролей пользователя
# ============================================
# User role choices
# ============================================
class RoleChoices(models.TextChoices):
    """
    Роли пользователей в системе.
    User roles in the system.
    """

    CLIENT = "client", "Клиент / Client"
    ADMIN = "admin", "Администратор / Administrator"


# ============================================
# Кастомная модель пользователя
# ============================================
# Custom user model
# ============================================
class CustomUser(AbstractUser):
    """
    Кастомная модель пользователя с дополнительными полями.
    Custom user model with additional fields.
    """

    # ============================================
    # Переопределение username (используем email)
    # ============================================
    # Override username (use email instead)
    # ============================================
    username = None  # type: ignore[assignment]
    email = models.EmailField(
        unique=True,
        verbose_name="Email",
        help_text="Уникальный email пользователя / Unique user email",
    )

    # ============================================
    # Дополнительные поля / Additional fields
    # ============================================
    phone = models.CharField(
        max_length=20,
        blank=True,
        default="",
        verbose_name="Телефон",
        help_text="Номер телефона / Phone number",
    )
    avatar = models.ImageField(
        upload_to="users/avatars/",
        blank=True,
        default="",
        verbose_name="Аватар",
        help_text="Фотография пользователя / User photo",
    )
    role = models.CharField(
        max_length=10,
        choices=RoleChoices.choices,
        default=RoleChoices.CLIENT,
        verbose_name="Роль",
        help_text="Роль пользователя в системе / User role in the system",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата регистрации",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления",
    )

    # ============================================
    # Настройка менеджера / Manager setup
    # ============================================
    objects = CustomUserManager()  # type: ignore[misc, assignment]

    # ============================================
    # Поля для аутентификации / Authentication fields
    # ============================================
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    # ============================================
    # Метаданные модели / Model metadata
    # ============================================
    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ["-created_at"]

    # ============================================
    # Строковое представление / String representation
    # ============================================
    def __str__(self) -> str:
        return self.email

    # ============================================
    # Проверка, является ли пользователь администратором
    # ============================================
    # Check if user is an administrator
    # ============================================
    @property
    def is_admin(self) -> bool:
        """
        Проверка, является ли пользователь администратором.
        Check if the user is an administrator.
        """
        return self.role == RoleChoices.ADMIN or self.is_superuser
