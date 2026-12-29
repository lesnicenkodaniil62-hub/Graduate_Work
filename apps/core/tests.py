# ============================================
# Тесты приложения core
# ============================================
# Tests for the core application
# ============================================
import pytest
from django.core.exceptions import ValidationError
from django.test import Client
from django.urls import reverse


# ============================================
# Тесты главной страницы
# ============================================
# Index page tests
# ============================================
@pytest.mark.django_db
class TestIndexView:
    def test_index_page_status_code(self, client: Client) -> None:
        url = reverse("core:index")
        response = client.get(url)
        assert response.status_code == 200

    def test_index_page_template(self, client: Client) -> None:
        url = reverse("core:index")
        response = client.get(url)
        assert "core/index.html" in [t.name for t in response.templates]

    def test_index_page_contains_title(self, client: Client) -> None:
        url = reverse("core:index")
        response = client.get(url)
        content = response.content.decode("utf-8")
        assert "Теремок" in content or "теремок" in content.lower()


# ============================================
# Тесты страницы "О ресторане"
# ============================================
# About page tests
# ============================================
@pytest.mark.django_db
class TestAboutView:
    def test_about_page_status_code(self, client: Client) -> None:
        url = reverse("core:about")
        response = client.get(url)
        assert response.status_code == 200

    def test_about_page_template(self, client: Client) -> None:
        url = reverse("core:about")
        response = client.get(url)
        assert "core/about.html" in [t.name for t in response.templates]


# ============================================
# Тесты формы обратной связи на главной странице
# ============================================
# Feedback form tests on home page
# ============================================
@pytest.mark.django_db
class TestFeedbackForm:
    def test_feedback_form_valid_data(self, client: Client) -> None:
        url = reverse("core:index")
        data = {
            "name": "Иван Иванов",
            "phone": "+7 (900) 555-66-77",
            "email": "ivan@example.com",
            "message": "Отличный ресторан!",
        }
        response = client.post(url, data)
        assert response.status_code == 200

    def test_feedback_form_invalid_data(self, client: Client) -> None:
        url = reverse("core:index")
        data = {
            "name": "",
            "phone": "абвгд",
            "email": "ivan@example.com",
            "message": "Тест",
        }
        response = client.post(url, data)
        assert response.status_code == 200


# ============================================
# Тесты валидатора телефона
# ============================================
# Phone validator tests
# ============================================
class TestPhoneValidator:
    def test_valid_phone_format(self) -> None:
        from apps.core.validators import validate_russian_phone

        validate_russian_phone("+7 (900) 555-66-77")

    def test_invalid_phone_format(self) -> None:
        from apps.core.validators import validate_russian_phone

        with pytest.raises(ValidationError):
            validate_russian_phone("+79005556677")
