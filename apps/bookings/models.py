# ============================================
# Модели приложения bookings
# ============================================
# Models of the bookings application
# ============================================
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


# ============================================
# Зоны ресторана
# ============================================
# Restaurant zones
# ============================================
class TableZone(models.TextChoices):
    """
    Перечисление зон ресторана.
    Enumeration of restaurant zones.
    """

    MAIN_HALL = "main_hall", "Основной зал"
    VIP_ROOM = "vip_room", "VIP-комната"
    TERRACE = "terrace", "Веранда"


# ============================================
# Статусы бронирования
# ============================================
# Booking statuses
# ============================================
class BookingStatus(models.TextChoices):
    """
    Перечисление статусов бронирования.
    Enumeration of booking statuses.
    """

    PENDING = "pending", "Ожидает подтверждения"
    CONFIRMED = "confirmed", "Подтверждено"
    CANCELLED = "cancelled", "Отменено"
    COMPLETED = "completed", "Завершено"


# ============================================
# Модель стола
# ============================================
# Table model
# ============================================
class Table(models.Model):
    """
    Модель стола в ресторане.
    Model of a table in the restaurant.
    """

    # ============================================
    # Основные поля / Main fields
    # ============================================
    name = models.CharField(
        max_length=50, verbose_name="Название стола", help_text="Например: Стол 1, VIP-1, Терраса-2"
    )
    capacity = models.PositiveSmallIntegerField(verbose_name="Вместимость", help_text="Максимальное количество гостей")
    zone = models.CharField(
        max_length=20,
        choices=TableZone.choices,
        default=TableZone.MAIN_HALL,
        verbose_name="Зона",
        help_text="Расположение стола в ресторане",
    )
    location = models.CharField(
        max_length=100, blank=True, verbose_name="Дополнительное описание", help_text="Например: у окна, в центре зала"
    )

    # ============================================
    # Координаты для схемы зала (0-100 в процентах)
    # ============================================
    # Coordinates for hall layout (0-100 in percent)
    # ============================================
    position_x = models.PositiveSmallIntegerField(
        default=50, verbose_name="Позиция X (%)", help_text="Горизонтальная позиция на схеме (0-100%)"
    )
    position_y = models.PositiveSmallIntegerField(
        default=50, verbose_name="Позиция Y (%)", help_text="Вертикальная позиция на схеме (0-100%)"
    )

    # ============================================
    # Статус активности / Activity status
    # ============================================
    is_active = models.BooleanField(
        default=True, verbose_name="Активен", help_text="Доступен ли стол для бронирования"
    )

    # ============================================
    # Метаданные / Metadata
    # ============================================
    class Meta:
        verbose_name = "Стол"
        verbose_name_plural = "Столы"
        ordering = ["zone", "name"]

    # ============================================
    # Строковое представление / String representation
    # ============================================
    def __str__(self) -> str:
        return f"{self.name} ({self.get_zone_display()}, {self.capacity} мест)"

    # ============================================
    # Получение CSS-класса для зоны
    # ============================================
    # Getting CSS class for zone
    # ============================================
    def get_zone_css_class(self) -> str:
        """
        Возвращает CSS-класс для визуального оформления зоны.
        Returns CSS class for visual zone styling.
        """
        zone_classes: dict[str, str] = {
            TableZone.MAIN_HALL: "zone-main-hall",
            TableZone.VIP_ROOM: "zone-vip-room",
            TableZone.TERRACE: "zone-terrace",
        }
        return zone_classes.get(self.zone, "zone-main-hall")


# ============================================
# Модель бронирования
# ============================================
# Booking model
# ============================================
class Booking(models.Model):
    """
    Модель бронирования столика.
    Model of table booking.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings", verbose_name="Пользователь"
    )
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name="bookings", verbose_name="Стол")
    date = models.DateField(verbose_name="Дата бронирования")
    start_time = models.TimeField(verbose_name="Время начала")
    end_time = models.TimeField(verbose_name="Время окончания")
    guests_count = models.PositiveSmallIntegerField(verbose_name="Количество гостей")
    status = models.CharField(
        max_length=20, choices=BookingStatus.choices, default=BookingStatus.PENDING, verbose_name="Статус"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    # ============================================
    # Метаданные / Metadata
    # ============================================
    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
        ordering = ["-date", "-start_time"]

    # ============================================
    # Строковое представление / String representation
    # ============================================
    def __str__(self) -> str:
        return f"{self.user} — {self.table.name} " f"({self.date}, {self.start_time}-{self.end_time})"

    # ============================================
    # Валидация модели (Защита от овербукинга)
    # ============================================
    # Model validation (Overbooking protection)
    # ============================================
    def clean(self) -> None:
        """
        Проверка корректности данных перед сохранением.
        Validation of data before saving.
        """
        super().clean()

        # 1. Проверка: количество гостей не превышает вместимость стола
        # Check: guests count does not exceed table capacity
        if self.guests_count > self.table.capacity:
            raise ValidationError(
                {
                    "guests_count": (
                        f"Количество гостей ({self.guests_count}) превышает "
                        f"вместимость стола ({self.table.capacity})."
                    )
                }
            )

        # 2. Проверка: время окончания и начала не должны быть пустыми
        # Check: end time and start time must not be empty
        if not self.start_time or not self.end_time:
            raise ValidationError("Время начала и окончания бронирования должны быть указаны.")

        # 3. Проверка: время окончания должно быть позже времени начала
        # Check: end time must be after start time
        if self.end_time <= self.start_time:
            raise ValidationError({"end_time": "Время окончания должно быть позже времени начала."})

        # 4. Проверка: отсутствие пересечений с другими активными бронями
        # Check: no overlaps with other active bookings (Overbooking)
        overlapping_bookings = Booking.objects.filter(
            table=self.table, date=self.date, status__in=[BookingStatus.PENDING, BookingStatus.CONFIRMED]
        ).exclude(pk=self.pk)

        # Логика пересечения интервалов: (StartA <= EndB) и (EndA >= StartB)
        # Interval overlap logic: (StartA <= EndB) and (EndA >= StartB)
        for booking in overlapping_bookings:
            if self.start_time < booking.end_time and self.end_time > booking.start_time:
                error_message = (
                    f"Стол {self.table.name} уже забронирован на это время "
                    f"({booking.start_time} - {booking.end_time})."
                )
                raise ValidationError(error_message)
