# ============================================
# Тесты приложения core
# ============================================
# Tests for the core application
# ============================================
import pytest
from django.test import Client
from django.urls import reverse


# ============================================
# Тесты главной страницы
# ============================================
# Index page tests
# ============================================
@pytest.mark.django_db
class TestIndexView:
    """
    Тесты главной страницы.
    Tests for the index page.
    """

    def test_index_page_status_code(self, client: Client) -> None:
        """
        Проверка статуса ответа главной страницы (200 OK).
        Check the response status of the index page (200 OK).
        """
        url = reverse("core:index")
        response = client.get(url)
        assert response.status_code == 200

    def test_index_page_template(self, client: Client) -> None:
        """
        Проверка использования правильного шаблона.
        Check the use of the correct template.
        """
        url = reverse("core:index")
        response = client.get(url)
        assert "core/index.html" in [t.name for t in response.templates]

    def test_index_page_contains_title(self, client: Client) -> None:
        """
        Проверка наличия заголовка на странице.
        Check for the presence of a title on the page.
        """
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
    """
    Тесты страницы "О ресторане".
    Tests for the about page.
    """

    def test_about_page_status_code(self, client: Client) -> None:
        """
        Проверка статуса ответа страницы "О ресторане" (200 OK).
        Check the response status of the about page (200 OK).
        """
        url = reverse("core:about")
        response = client.get(url)
        assert response.status_code == 200

    def test_about_page_template(self, client: Client) -> None:
        """
        Проверка использования правильного шаблона.
        Check the use of the correct template.
        """
        url = reverse("core:about")
        response = client.get(url)
        assert "core/about.html" in [t.name for t in response.templates]


# ============================================
# Тесты формы обратной связи
# ============================================
# Feedback form tests
# ============================================
@pytest.mark.django_db
class TestFeedbackView:
    """
    Тесты формы обратной связи.
    Tests for the feedback form.
    """

    def test_feedback_page_status_code(self, client: Client) -> None:
        """
        Проверка статуса ответа страницы формы (200 OK).
        Check the response status of the form page (200 OK).
        """
        url = reverse("core:feedback")
        response = client.get(url)
        assert response.status_code == 200

    def test_feedback_form_valid_data(self, client: Client) -> None:
        """
        Проверка успешной отправки формы с валидными данными.
        Check successful form submission with valid data.
        """
        url = reverse("core:feedback")
        data = {
            "name": "Иван Иванов",
            "phone": "+79001234567",
            "email": "ivan@example.com",
            "message": "Отличный ресторан!",
        }
        response = client.post(url, data)
        # После успешной отправки должен быть редирект
        # After successful submission, there should be a redirect
        assert response.status_code in [200, 302]

    def test_feedback_form_empty_name(self, client: Client) -> None:
        """
        Проверка валидации: пустое имя.
        Validation check: empty name.
        """
        url = reverse("core:feedback")
        data = {
            "name": "",
            "phone": "+79001234567",
            "email": "ivan@example.com",
            "message": "Тест",
        }
        response = client.post(url, data)
        # Форма должна вернуть ошибки
        # Form should return errors
        assert response.status_code == 200
        assert response.context["form"].errors

    def test_feedback_form_empty_message(self, client: Client) -> None:
        """
        Проверка валидации: пустое сообщение.
        Validation check: empty message.
        """
        url = reverse("core:feedback")
        data = {
            "name": "Иван",
            "phone": "+79001234567",
            "email": "ivan@example.com",
            "message": "",
        }
        response = client.post(url, data)
        assert response.status_code == 200
        assert response.context["form"].errors

    def test_feedback_form_invalid_phone(self, client: Client) -> None:
        """
        Проверка валидации: некорректный формат телефона.
        Validation check: incorrect phone format.
        """
        url = reverse("core:feedback")
        data = {
            "name": "Иван",
            "phone": "абвгд",
            "email": "ivan@example.com",
            "message": "Тест",
        }
        response = client.post(url, data)
        assert response.status_code == 200
        # Должна быть ошибка валидации телефона
        # There should be a phone validation error
        assert response.context["form"].errors


from django.test import TestCase

# Create your tests here.
