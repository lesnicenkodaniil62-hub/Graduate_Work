# ============================================
# Представления (views) приложения users
# ============================================
# Views for the users application
# ============================================
from typing import cast

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from .forms import UserLoginForm, UserProfileForm, UserRegistrationForm
from .models import CustomUser


# ============================================
# Регистрация пользователя
# ============================================
# User registration
# ============================================
class UserRegistrationView(CreateView):
    """
    Представление для регистрации нового пользователя.
    View for registering a new user.
    """

    form_class = UserRegistrationForm
    template_name = "users/register.html"
    success_url = reverse_lazy("users:login")

    def form_valid(self, form):
        """
        Обработка успешной регистрации.
        Handling successful registration.
        """
        response = super().form_valid(form)
        messages.success(self.request, "Регистрация прошла успешно! Теперь вы можете войти в систему.")
        return response

    def form_invalid(self, form):
        """
        Обработка ошибок валидации.
        Handling validation errors.
        """
        messages.error(self.request, "Пожалуйста, исправьте ошибки в форме.")
        return super().form_invalid(form)


# ============================================
# Вход пользователя
# ============================================
# User login
# ============================================
def user_login_view(request):
    """
    Представление для входа пользователя в систему.
    View for user login.
    """
    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = cast(CustomUser, form.get_user())
            login(request, user)
            messages.success(request, f"Добро пожаловать, {user.first_name}!")
            return redirect("users:profile")
        else:
            messages.error(request, "Неверный email или пароль.")
    else:
        form = UserLoginForm()

    return render(request, "users/login.html", {"form": form})


# ============================================
# Выход пользователя
# ============================================
# User logout
# ============================================
def user_logout_view(request):
    """
    Представление для выхода пользователя из системы.
    View for user logout.
    """
    logout(request)
    messages.info(request, "Вы вышли из системы.")
    return redirect("core:index")


# ============================================
# Личный кабинет (профиль)
# ============================================
# User profile
# ============================================
class UserProfileView(LoginRequiredMixin, TemplateView):
    """
    Представление для просмотра профиля пользователя.
    View for viewing user profile.
    """

    template_name = "users/profile.html"
    login_url = "users:login"


# ============================================
# Редактирование профиля
# ============================================
# Profile edit
# ============================================
class UserProfileEditView(LoginRequiredMixin, UpdateView):
    """
    Представление для редактирования профиля пользователя.
    View for editing user profile.
    """

    form_class = UserProfileForm
    template_name = "users/profile_edit.html"
    success_url = reverse_lazy("users:profile")
    login_url = "users:login"

    def get_object(self, queryset=None):
        """
        Получение текущего пользователя.
        Getting the current user.
        """
        return self.request.user

    def form_valid(self, form):
        """
        Обработка успешного сохранения профиля.
        Handling successful profile save.
        """
        messages.success(self.request, "Профиль успешно обновлён.")
        return super().form_valid(form)

    def form_invalid(self, form):
        """
        Обработка ошибок валидации.
        Handling validation errors.
        """
        messages.error(self.request, "Пожалуйста, исправьте ошибки в форме.")
        return super().form_invalid(form)
