# ============================================
# Формы приложения core
# ============================================
# Forms of the core application
# ============================================
from django import forms

from .models import Feedback
from .validators import validate_russian_phone


# ============================================
# Форма обратной связи
# ============================================
# Feedback form
# ============================================
class FeedbackForm(forms.ModelForm):
    """
    Форма для отправки сообщений обратной связи.
    Form for submitting feedback messages.
    """

    # ============================================
    # Переопределение поля phone: обязательное + маска + валидатор
    # ============================================
    # Override phone field: required + mask + validator
    # ============================================
    phone = forms.CharField(
        max_length=20,
        required=True,
        validators=[validate_russian_phone],
        widget=forms.TextInput(
            attrs={
                "class": "form-control phone-mask",
                "placeholder": "+7 (___) ___-__-__",
            }
        ),
        label="Телефон",
        help_text="Формат: +7 (XXX) XXX-XX-XX / Format: +7 (XXX) XXX-XX-XX",
    )

    # ============================================
    # Метаданные формы / Form metadata
    # ============================================
    class Meta:
        model = Feedback
        fields = ["name", "email", "phone", "message"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ваше имя",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "your@email.com",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Ваше сообщение...",
                    "rows": 4,
                }
            ),
        }
        labels = {
            "name": "Имя",
            "email": "Email",
            "message": "Сообщение",
        }
