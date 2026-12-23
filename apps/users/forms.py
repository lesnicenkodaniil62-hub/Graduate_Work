# ============================================
# Формы приложения users
# ============================================
# Forms of the users application
# ============================================
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from apps.core.validators import validate_russian_phone

from .models import CustomUser


# ============================================
# Форма регистрации пользователя
# ============================================
# User registration form
# ============================================
class UserRegistrationForm(UserCreationForm):
    """
    Форма для регистрации нового пользователя.
    Form for registering a new user.
    """

    # ============================================
    # Переопределение поля phone: маска + валидатор
    # ============================================
    # Override phone field: mask + validator
    # ============================================
    phone = forms.CharField(
        max_length=20,
        required=False,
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
        model = CustomUser
        fields = ["email", "first_name", "last_name", "phone", "password1", "password2"]
        widgets = {
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "your@email.com",
                }
            ),
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Иван",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Иванов",
                }
            ),
            "password1": forms.PasswordInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Пароль",
                }
            ),
            "password2": forms.PasswordInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Подтверждение пароля",
                }
            ),
        }
        labels = {
            "email": "Email",
            "first_name": "Имя",
            "last_name": "Фамилия",
            "password1": "Пароль",
            "password2": "Подтверждение пароля",
        }


# ============================================
# Форма входа пользователя
# ============================================
# User login form
# ============================================
class UserLoginForm(AuthenticationForm):
    """
    Форма для входа пользователя в систему.
    Form for user login.
    """

    # ============================================
    # Переопределение полей / Field override
    # ============================================
    username = forms.EmailField(
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "your@email.com",
            }
        ),
        label="Email",
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Пароль",
            }
        ),
        label="Пароль",
    )


# ============================================
# Форма редактирования профиля
# ============================================
# Profile edit form
# ============================================
class UserProfileForm(forms.ModelForm):
    """
    Форма для редактирования профиля пользователя.
    Form for editing user profile.
    """

    # ============================================
    # Переопределение поля phone: маска + валидатор
    # ============================================
    # Override phone field: mask + validator
    # ============================================
    phone = forms.CharField(
        max_length=20,
        required=False,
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
        model = CustomUser
        fields = ["first_name", "last_name", "phone", "avatar"]
        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Иван",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Иванов",
                }
            ),
            "avatar": forms.ClearableFileInput(
                attrs={
                    "class": "form-control",
                }
            ),
        }
        labels = {
            "first_name": "Имя",
            "last_name": "Фамилия",
            "avatar": "Аватар",
        }
