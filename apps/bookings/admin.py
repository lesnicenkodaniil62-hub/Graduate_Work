# ============================================
# Регистрация моделей в админ-панели
# ============================================
# Registering models in the admin panel
# ============================================
from django.contrib import admin

from .models import Booking, Table


# ============================================
# Админ-класс для модели Table
# ============================================
# Admin class for the Table model
# ============================================
@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    """
    Настройки отображения модели стола в админ-панели.
    Settings for displaying the table model in the admin panel.
    """

    list_display = ("name", "capacity", "location", "is_active")
    list_filter = ("location", "is_active")
    search_fields = ("name",)
    list_editable = ("is_active",)


# ============================================
# Админ-класс для модели Booking
# ============================================
# Admin class for the Booking model
# ============================================
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """
    Настройки отображения модели бронирования в админ-панели.
    Settings for displaying the booking model in the admin panel.
    """

    list_display = ("user", "table", "date", "start_time", "end_time", "guests_count", "status")
    list_filter = ("status", "date", "table__location")
    search_fields = ("user__email", "user__first_name", "user__last_name", "table__name")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-date", "-start_time")

    # ============================================
    # Ограничение выбора столов в админке только активными
    # ============================================
    # Limit table selection in admin to active tables only
    # ============================================
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "table":
            kwargs["queryset"] = Table.objects.filter(is_active=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
