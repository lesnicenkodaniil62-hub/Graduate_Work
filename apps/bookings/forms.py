# ============================================
# Формы приложения bookings
# ============================================
# Forms of the bookings application
# ============================================
from datetime import datetime, timedelta
from typing import Any

from django import forms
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
    # Метаданные формы / Form metadata
    # ============================================
    class Meta:
        model = Booking
        fields = ["table", "date", "start_time", "guests_count"]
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
    # Автоматический расчёт end_time (start_time + 2 часа)
    # ============================================
    # Automatic calculation of end_time (start_time + 2 hours)
    # ============================================
    def clean(self) -> dict[str, Any]:
        cleaned_data: dict[str, Any] | None = super().clean()

        # Django всегда возвращает dict из clean(), но mypy этого не знает
        # Django always returns dict from clean(), but mypy doesn't know that
        if cleaned_data is None:
            cleaned_data = {}

        start_time = cleaned_data.get("start_time")

        if start_time:
            # Парсим время и добавляем 2 часа
            # Parse time and add 2 hours
            time_obj = datetime.strptime(start_time, "%H:%M").time()
            end_time_obj = (datetime.combine(timezone.now().date(), time_obj) + timedelta(hours=2)).time()
            cleaned_data["end_time"] = end_time_obj

        return cleaned_data
