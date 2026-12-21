# ============================================
# Формы приложения core
# ============================================
# Forms of the core application
# ============================================
from django import forms

from .models import Feedback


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
            "phone": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "+7 (___) ___-__-__",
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
            "phone": "Телефон",
            "message": "Сообщение",
        }
