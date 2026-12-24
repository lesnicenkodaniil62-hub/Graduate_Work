# ============================================
# Формы приложения bookings
# ============================================
# Forms of the bookings application
# ============================================
from datetime import datetime, timedelta
from typing import Any

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Booking


# ============================================
# Форма бронирования столика
# ============================================
# Table booking form
# ============================================
class BookingForm(forms.ModelForm):
    """
    Форма для бронирования столика.
    Form for booking a table.
    """

    # ============================================
    # Переопределение поля date: только будущие даты
    # ============================================
    # Override date field: only future dates
    # ============================================
    date = forms.DateField(
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": "form-control",
                "min": timezone.now().date().isoformat(),
            }
        ),
        label="Дата",
    )

    # ============================================
    # Переопределение поля start_time: выбор из слотов
    # ============================================
    # Override start_time field: selection from slots
    # ============================================
    start_time = forms.TypedChoiceField(
        choices=[
            ("10:00", "10:00"),
            ("12:00", "12:00"),
            ("14:00", "14:00"),
            ("16:00", "16:00"),
            ("18:00", "18:00"),
            ("20:00", "20:00"),
        ],
        coerce=str,
        widget=forms.Select(
            attrs={
                "class": "form-control",
            }
        ),
        label="Время начала",
    )

    # ============================================
    # Поле end_time: необязательное, вычисляется автоматически
    # ============================================
    # Field end_time: optional, calculated automatically
    # ============================================
    end_time = forms.TimeField(
        required=False,
        widget=forms.HiddenInput(),
    )

    # ============================================
    # Метаданные формы / Form metadata
    # ============================================
    class Meta:
        model = Booking
        fields = ["table", "date", "start_time", "end_time", "guests_count"]
        widgets = {
            "table": forms.HiddenInput(),
            "guests_count": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "min": 1,
                    "placeholder": "Количество гостей",
                }
            ),
        }
        labels = {
            "guests_count": "Количество гостей",
        }

    # ============================================
    # Автоматический расчёт end_time и проверка прошедшего времени
    # ============================================
    # Automatic calculation of end_time and past time validation
    # ============================================
    def clean(self) -> dict[str, Any]:
        cleaned_data: dict[str, Any] | None = super().clean()
        if cleaned_data is None:
            cleaned_data = {}

        start_time = cleaned_data.get("start_time")
        booking_date = cleaned_data.get("date")

        if not start_time:
            raise ValidationError({"start_time": "Время начала обязательно."})

        if not booking_date:
            raise ValidationError({"date": "Дата бронирования обязательна."})

        # Парсим время начала
        # Parse start time
        time_obj = datetime.strptime(start_time, "%H:%M").time()

        # ============================================
        # Проверка 1: Дата не должна быть в прошлом
        # ============================================
        # Check 1: Date must not be in the past
        # ============================================
        today = timezone.now().date()
        if booking_date < today:
            raise ValidationError({"date": "Нельзя забронировать столик на прошедшую дату."})

        # ============================================
        # Проверка 2: Если дата — сегодня, время не должно быть в прошлом
        # ============================================
        # Check 2: If date is today, time must not be in the past
        # ============================================
        if booking_date == today:
            current_time = timezone.now().time()
            if time_obj <= current_time:
                raise ValidationError(
                    {
                        "start_time": (
                            f"Нельзя забронировать столик на прошедшее время. "
                            f'Сейчас {current_time.strftime("%H:%M")}.'
                        )
                    }
                )

        # ============================================
        # Расчёт времени окончания (start_time + 2 часа)
        # ============================================
        # Calculation of end time (start_time + 2 hours)
        # ============================================
        end_time_obj = (datetime.combine(timezone.now().date(), time_obj) + timedelta(hours=2)).time()

        # Гарантированно добавляем end_time в очищенные данные
        # Guaranteed to add end_time to cleaned data
        cleaned_data["end_time"] = end_time_obj

        return cleaned_data

    # ============================================
    # Сохранение с автоматическим end_time
    # ============================================
    # Saving with automatic end_time
    # ============================================
    def save(self, commit: bool = True) -> Booking:
        instance = super().save(commit=False)
        # Присваиваем вычисленное время окончания экземпляру модели
        # Assign calculated end time to the model instance
        instance.end_time = self.cleaned_data.get("end_time")

        if commit:
            instance.save()
        return instance
