# ============================================
# Модели приложения bookings
# ============================================
# Models of the bookings application
# ============================================
from django.core.exceptions import ValidationError
from django.db import models

from apps.users.models import CustomUser


# ============================================
# Выбор статуса бронирования
# ============================================
# Booking status choices
# ============================================
class BookingStatus(models.TextChoices):
    """
    Статусы бронирования столика.
    Table booking statuses.
    """

    PENDING = "pending", "Ожидает подтверждения / Pending"
    CONFIRMED = "confirmed", "Подтверждено / Confirmed"
    CANCELLED = "cancelled", "Отменено / Cancelled"
    COMPLETED = "completed", "Завершено / Completed"


# ============================================
# Выбор расположения стола
# ============================================
# Table location choices
# ============================================
class TableLocation(models.TextChoices):
    """
    Расположение столов в ресторане.
    Table locations in the restaurant.
    """

    MAIN_HALL = "main_hall", "Основной зал / Main Hall"
    VERANDA = "veranda", "Веранда / Veranda"
    VIP = "vip", "VIP-комната / VIP Room"


# ============================================
# Модель стола
# ============================================
# Table model
# ============================================
class Table(models.Model):
    """
    Модель столика в ресторане.
    Restaurant table model.
    """

    name = models.CharField(
        max_length=50,
        verbose_name="Название/Номер стола",
        help_text="Например: Стол у окна 1 / e.g., Window Table 1",
    )
    capacity = models.PositiveIntegerField(
        verbose_name="Вместимость (чел.)",
        help_text="Максимальное количество гостей / Maximum number of guests",
    )
    location = models.CharField(
        max_length=20,
        choices=TableLocation.choices,
        default=TableLocation.MAIN_HALL,
        verbose_name="Расположение",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Активен",
        help_text="Можно ли бронировать этот стол / Can this table be booked",
    )

    class Meta:
        verbose_name = "Стол"
        verbose_name_plural = "Столы"
        ordering = ["location", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.capacity} чел., {self.get_location_display()})"


# ============================================
# Модель бронирования
# ============================================
# Booking model
# ============================================
class Booking(models.Model):
    """
    Модель бронирования столика пользователем.
    Table booking model by a user.
    """

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="bookings",
        verbose_name="Пользователь",
    )
    table = models.ForeignKey(
        Table,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="Стол",
    )
    date = models.DateField(
        verbose_name="Дата бронирования",
    )
    start_time = models.TimeField(
        verbose_name="Время начала",
    )
    end_time = models.TimeField(
        verbose_name="Время окончания",
    )
    guests_count = models.PositiveIntegerField(
        verbose_name="Количество гостей",
    )
    status = models.CharField(
        max_length=20,
        choices=BookingStatus.choices,
        default=BookingStatus.PENDING,
        verbose_name="Статус",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления",
    )

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
        ordering = ["-date", "-start_time"]
        # ============================================
        # Защита от дубликатов на уровне БД (дополнительная защита)
        # ============================================
        # Database-level duplicate protection (additional safeguard)
        # ============================================
        constraints = [
            models.UniqueConstraint(
                fields=["table", "date", "start_time", "end_time"], name="unique_table_booking_time"
            )
        ]

    def __str__(self) -> str:
        return f"Бронь: {self.table.name} на {self.date} {self.start_time} " f"({self.user.email})"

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

        # 2. Проверка: время окончания и начала не должны быть пустыми (Защита от None)
        # Check: end time and start time must not be empty (Protection against None)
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

    def save(self, *args, **kwargs) -> None:
        """
        Переопределение метода save для вызова clean().
        Overriding save method to call clean().
        """
        self.full_clean()
        super().save(*args, **kwargs)
