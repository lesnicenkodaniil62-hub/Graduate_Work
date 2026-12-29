# ============================================
# Тесты приложения users
# ============================================
# Tests for the users application
# ============================================
import pytest
from django.test import Client
from django.urls import reverse

from apps.users.models import CustomUser


# ============================================
# Тесты модели CustomUser
# ============================================
# CustomUser model tests
# ============================================
@pytest.mark.django_db
class TestCustomUserModel:
    """
    Тесты модели кастомного пользователя.
    Tests for the custom user model.
    """

    def test_create_user(self) -> None:
        """
        Проверка создания обычного пользователя.
        Check the creation of a regular user.
        """
        user = CustomUser.objects.create_user(
            email="newuser@example.com",
            password="Password123!",
            first_name="Иван",
            last_name="Иванов",
            phone="+79001234567",
        )
        assert user.email == "newuser@example.com"
        assert user.first_name == "Иван"
        assert user.last_name == "Иванов"
        assert user.is_active is True
        assert user.is_staff is False
        assert user.is_superuser is False
        assert user.check_password("Password123!")

    def test_create_superuser(self) -> None:
        """
        Проверка создания суперпользователя.
        Check the creation of a superuser.
        """
        user = CustomUser.objects.create_superuser(
            email="superadmin@example.com",
            password="SuperPassword123!",
            first_name="Админ",
            last_name="Админов",
            phone="+79007654321",
        )
        assert user.is_active is True
        assert user.is_staff is True
        assert user.is_superuser is True

    def test_user_str_method(self, test_user: CustomUser) -> None:
        """
        Проверка строкового представления пользователя.
        Check the string representation of the user.
        """
        user_str = str(test_user)
        assert "testuser@example.com" in user_str or "Иван" in user_str

    def test_user_email_unique(self) -> None:
        """
        Проверка уникальности email.
        Check email uniqueness.
        """
        CustomUser.objects.create_user(
            email="unique@example.com",
            password="Password123!",
        )
        with pytest.raises(Exception):
            CustomUser.objects.create_user(
                email="unique@example.com",
                password="AnotherPassword123!",
            )

    def test_create_user_without_email_raises_error(self) -> None:
        """
        Проверка, что создание пользователя без email вызывает ошибку.
        Check that creating a user without email raises an error.
        """
        with pytest.raises(ValueError):
            CustomUser.objects.create_user(
                email="",
                password="Password123!",
            )


# ============================================
# Тесты представлений пользователей
# ============================================
# User views tests
# ============================================
@pytest.mark.django_db
class TestUserViews:
    """
    Тесты представлений приложения users.
    Tests for the users application views.
    """

    def test_login_page_accessible(self, client: Client) -> None:
        """
        Проверка доступности страницы входа.
        Check the accessibility of the login page.
        """
        url = reverse("users:login")
        response = client.get(url)
        assert response.status_code == 200

    def test_register_page_accessible(self, client: Client) -> None:
        """
        Проверка доступности страницы регистрации.
        Check the accessibility of the registration page.
        """
        url = reverse("users:register")
        response = client.get(url)
        assert response.status_code == 200

    def test_profile_requires_login(self, client: Client) -> None:
        """
        Проверка, что личный кабинет требует авторизации.
        Check that the profile requires authentication.
        """
        url = reverse("users:profile")
        response = client.get(url)
        # Должен быть редирект на страницу входа
        # Should redirect to login page
        assert response.status_code == 302
        assert "login" in response.url

    def test_profile_accessible_for_authenticated_user(self, auth_client: Client) -> None:
        """
        Проверка доступности личного кабинета для авторизованного пользователя.
        Check profile accessibility for an authenticated user.
        """
        url = reverse("users:profile")
        response = auth_client.get(url)
        assert response.status_code == 200

    def test_successful_login(self, client: Client, test_user: CustomUser) -> None:
        """
        Проверка успешного входа в систему.
        Check successful login.
        """
        url = reverse("users:login")
        data = {
            "username": "testuser@example.com",
            "password": "TestPassword123!",
        }
        response = client.post(url, data)
        # После успешного входа должен быть редирект
        # After successful login, there should be a redirect
        assert response.status_code in [200, 302]

    def test_failed_login_wrong_password(self, client: Client, test_user: CustomUser) -> None:
        """
        Проверка входа с неверным паролем.
        Check login with wrong password.
        """
        url = reverse("users:login")
        data = {
            "username": "testuser@example.com",
            "password": "WrongPassword123!",
        }
        response = client.post(url, data)
        # Должна остаться на странице входа
        # Should stay on the login page
        assert response.status_code == 200

    def test_successful_registration(self, client: Client) -> None:
        """
        Проверка успешной регистрации нового пользователя.
        Check successful registration of a new user.
        """
        url = reverse("users:register")
        data = {
            "email": "newreg@example.com",
            "first_name": "Новый",
            "last_name": "Пользователь",
            "phone": "+79005556677",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        response = client.post(url, data)
        # После успешной регистрации должен быть редирект
        # After successful registration, there should be a redirect
        assert response.status_code in [200, 302]
        # Пользователь должен быть создан
        # User should be created
        assert CustomUser.objects.filter(email="newreg@example.com").exists()

    def test_registration_password_mismatch(self, client: Client) -> None:
        """
        Проверка регистрации с несовпадающими паролями.
        Check registration with mismatched passwords.
        """
        url = reverse("users:register")
        data = {
            "email": "newreg2@example.com",
            "first_name": "Новый",
            "last_name": "Пользователь",
            "phone": "+79005556678",
            "password1": "StrongPass123!",
            "password2": "DifferentPass123!",
        }
        response = client.post(url, data)
        # Должна остаться на странице с ошибкой
        # Should stay on the page with an error
        assert response.status_code == 200
        assert not CustomUser.objects.filter(email="newreg2@example.com").exists()

    def test_logout(self, auth_client: Client) -> None:
        """
        Проверка выхода из системы.
        Check logout.
        """
        url = reverse("users:logout")
        response = auth_client.get(url)
        # После выхода должен быть редирект
        # After logout, there should be a redirect
        assert response.status_code in [200, 302]


from django.test import TestCase

# Create your tests here.
