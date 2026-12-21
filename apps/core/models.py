# ============================================
# Модели приложения core
# ============================================
# Models of the core application
# ============================================
from django.db import models


# ============================================
# Модель обратной связи
# ============================================
# Feedback model
# ============================================
class Feedback(models.Model):
    """
    Модель для хранения сообщений обратной связи от посетителей сайта.
    Model for storing feedback messages from website visitors.
    """

    # ============================================
    # Поля модели / Model fields
    # ============================================
    name = models.CharField(
        max_length=100,
        verbose_name="Имя",
        help_text="Ваше имя / Your name",
    )
    email = models.EmailField(
        verbose_name="Email",
        help_text="Ваш email / Your email",
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        default="",
        verbose_name="Телефон",
        help_text="Ваш телефон (необязательно) / Your phone (optional)",
    )
    message = models.TextField(
        verbose_name="Сообщение",
        help_text="Ваше сообщение / Your message",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    is_processed = models.BooleanField(
        default=False,
        verbose_name="Обработано",
        help_text="Отметка об обработке сообщения / Message processing mark",
    )

    # ============================================
    # Метаданные модели / Model metadata
    # ============================================
    class Meta:
        verbose_name = "Обратная связь"
        verbose_name_plural = "Обратная связь"
        ordering = ["-created_at"]

    # ============================================
    # Строковое представление объекта / String representation
    # ============================================
    def __str__(self) -> str:
        return f"Сообщение от {self.name} ({self.email})"
