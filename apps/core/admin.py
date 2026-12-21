# ============================================
# Регистрация моделей в админ-панели
# ============================================
# Registering models in the admin panel
# ============================================
from django.contrib import admin

from .models import Feedback


# ============================================
# Админ-класс для модели Feedback
# ============================================
# Admin class for the Feedback model
# ============================================
@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """
    Настройки отображения модели обратной связи в админ-панели.
    Settings for displaying the feedback model in the admin panel.
    """

    list_display = ("name", "email", "phone", "created_at", "is_processed")
    list_filter = ("is_processed", "created_at")
    search_fields = ("name", "email", "phone", "message")
    list_editable = ("is_processed",)
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)
