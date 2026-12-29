# ============================================
# Тесты приложения users
# ============================================
# Tests for the users application
# ============================================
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
    def test_create_user(self) -> None:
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
        user_str = str(test_user)
        assert "testuser@example.com" in user_str or "Иван" in user_str

    def test_user_email_unique(self) -> None:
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
    def test_login_page_accessible(self, client: Client) -> None:
        url = reverse("users:login")
        response = client.get(url)
        assert response.status_code == 200

    def test_register_page_accessible(self, client: Client) -> None:
        url = reverse("users:register")
        response = client.get(url)
        assert response.status_code == 200

    def test_profile_requires_login(self, client: Client) -> None:
        url = reverse("users:profile")
        response = client.get(url)
        assert response.status_code == 302
        assert "login" in response.url

    def test_profile_accessible_for_authenticated_user(self, auth_client: Client) -> None:
        url = reverse("users:profile")
        response = auth_client.get(url)
        assert response.status_code == 200

    def test_successful_login(self, client: Client, test_user: CustomUser) -> None:
        url = reverse("users:login")
        data = {
            "username": "testuser@example.com",
            "password": "TestPassword123!",
        }
        response = client.post(url, data)
        assert response.status_code in [200, 302]

    def test_failed_login_wrong_password(self, client: Client, test_user: CustomUser) -> None:
        url = reverse("users:login")
        data = {
            "username": "testuser@example.com",
            "password": "WrongPassword123!",
        }
        response = client.post(url, data)
        assert response.status_code == 200

    def test_successful_registration(self, client: Client) -> None:
        url = reverse("users:register")
        data = {
            "email": "newreg@example.com",
            "first_name": "Новый",
            "last_name": "Пользователь",
            "phone": "+7 (900) 555-66-77",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        response = client.post(url, data)

        if response.status_code == 200 and "form" in response.context:
            print("ОШИБКИ ФОРМЫ РЕГИСТРАЦИИ:", response.context["form"].errors)

        assert response.status_code in [200, 302]
        assert CustomUser.objects.filter(email="newreg@example.com").exists(), "Пользователь не был создан"

    def test_registration_password_mismatch(self, client: Client) -> None:
        url = reverse("users:register")
        data = {
            "email": "newreg2@example.com",
            "first_name": "Новый",
            "last_name": "Пользователь",
            "phone": "+7 (900) 555-66-78",
            "password1": "StrongPass123!",
            "password2": "DifferentPass123!",
        }
        response = client.post(url, data)
        assert response.status_code == 200
        assert not CustomUser.objects.filter(email="newreg2@example.com").exists()

    def test_logout(self, auth_client: Client) -> None:
        url = reverse("users:logout")
        response = auth_client.get(url)
        assert response.status_code in [200, 302]
