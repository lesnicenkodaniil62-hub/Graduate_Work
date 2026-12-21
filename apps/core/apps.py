# ============================================
# Конфигурация приложения core
# ============================================
# Core app configuration
# ============================================
from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'  # ← Должно быть именно так, а не просто 'core'
    verbose_name = 'Core'
