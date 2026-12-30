# ============================================
# Тесты приложения core
# ============================================
# Tests for the core application
# ============================================
from io import StringIO

import pytest
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import Client
from django.urls import reverse

from apps.bookings.models import Booking, Table, TableZone
from apps.users.models import CustomUser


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
# Тесты формы обратной связи на главной странице
# ============================================
# Feedback form tests on home page
# ============================================
@pytest.mark.django_db
class TestFeedbackForm:
    """
    Тесты формы обратной связи на главной странице.
    Tests for the feedback form on the home page.
    """

    def test_feedback_form_valid_data(self, client: Client) -> None:
        """
        Проверка успешной отправки формы обратной связи.
        Check successful feedback form submission.
        """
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
        """
        Проверка отправки формы с невалидными данными.
        Check submission of the form with invalid data.
        """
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
    """
    Тесты валидатора российского номера телефона.
    Tests for the Russian phone number validator.
    """

    def test_valid_phone_format(self) -> None:
        """
        Проверка валидного формата телефона.
        Check valid phone format.
        """
        from apps.core.validators import validate_russian_phone

        validate_russian_phone("+7 (900) 555-66-77")

    def test_invalid_phone_format(self) -> None:
        """
        Проверка невалидного формата телефона.
        Check invalid phone format.
        """
        from apps.core.validators import validate_russian_phone

        with pytest.raises(ValidationError):
            validate_russian_phone("+79005556677")


# ============================================
# Тесты генерации демо-пользователей
# ============================================
# Tests for generating demo users
# ============================================
@pytest.mark.django_db
class TestGenerateDemoUsers:
    """
    Тесты создания демо-пользователей.
    Tests for creating demo users.
    """

    def test_create_demo_users_default(self) -> None:
        """
        Проверка создания 5 демо-пользователей по умолчанию.
        Check creation of 5 demo users by default.
        """
        out = StringIO()
        call_command("generate_demo_data", "--users=5", stdout=out)

        demo_users = CustomUser.objects.filter(email__endswith="@demo.teremok.local")
        assert demo_users.count() == 5
        assert all(user.is_active for user in demo_users)

    def test_create_demo_users_custom_count(self) -> None:
        """
        Проверка создания пользовательского количества демо-пользователей.
        Check creation of a custom number of demo users.
        """
        out = StringIO()
        call_command("generate_demo_data", "--users=3", stdout=out)

        demo_users = CustomUser.objects.filter(email__endswith="@demo.teremok.local")
        assert demo_users.count() == 3

    def test_create_demo_users_idempotent(self) -> None:
        """
        Проверка идемпотентности: повторный запуск не создаёт дубликатов.
        Check idempotency: re-running does not create duplicates.
        """
        out = StringIO()
        call_command("generate_demo_data", "--users=2", stdout=out)
        call_command("generate_demo_data", "--users=2", stdout=out)

        demo_users = CustomUser.objects.filter(email__endswith="@demo.teremok.local")
        assert demo_users.count() == 2


# ============================================
# Тесты генерации демо-столов
# ============================================
# Tests for generating demo tables
# ============================================
@pytest.mark.django_db
class TestGenerateDemoTables:
    """
    Тесты создания демо-столов.
    Tests for creating demo tables.
    """

    def test_create_demo_tables(self) -> None:
        """
        Проверка создания демо-столов для всех зон.
        Check creation of demo tables for all zones.
        """
        out = StringIO()
        call_command("generate_demo_data", "--tables", stdout=out)

        demo_tables = Table.objects.filter(name__startswith="Демо-")
        assert demo_tables.count() == 16

    def test_create_demo_tables_zones(self) -> None:
        """
        Проверка, что столы созданы во всех зонах.
        Check that tables are created in all zones.
        """
        out = StringIO()
        call_command("generate_demo_data", "--tables", stdout=out)

        assert Table.objects.filter(name__startswith="Демо-", zone=TableZone.MAIN_HALL).exists()
        assert Table.objects.filter(name__startswith="Демо-", zone=TableZone.VIP_ROOM).exists()
        assert Table.objects.filter(name__startswith="Демо-", zone=TableZone.TERRACE).exists()

    def test_create_demo_tables_idempotent(self) -> None:
        """
        Проверка идемпотентности: повторный запуск не создаёт дубликатов.
        Check idempotency: re-running does not create duplicates.
        """
        out = StringIO()
        call_command("generate_demo_data", "--tables", stdout=out)
        call_command("generate_demo_data", "--tables", stdout=out)

        demo_tables = Table.objects.filter(name__startswith="Демо-")
        assert demo_tables.count() == 16


# ============================================
# Тесты генерации демо-бронирований
# ============================================
# Tests for generating demo bookings
# ============================================
@pytest.mark.django_db
class TestGenerateDemoBookings:
    """
    Тесты создания демо-бронирований.
    Tests for creating demo bookings.
    """

    def test_create_demo_bookings_requires_users_and_tables(self) -> None:
        """
        Проверка, что бронирования не создаются без пользователей и столов.
        Check that bookings are not created without users and tables.
        """
        out = StringIO()
        call_command("generate_demo_data", "--bookings", stdout=out)

        assert Booking.objects.count() == 0

    def test_create_demo_bookings_with_users_and_tables(self) -> None:
        """
        Проверка создания бронирований при наличии пользователей и столов.
        Check creation of bookings when users and tables exist.
        """
        out = StringIO()
        call_command("generate_demo_data", "--users=3", "--tables", stdout=out)
        call_command("generate_demo_data", "--bookings", stdout=out)

        assert Booking.objects.exists()
        assert all(booking.status == "confirmed" for booking in Booking.objects.all())


# ============================================
# Тесты создания всех демо-данных
# ============================================
# Tests for creating all demo data
# ============================================
@pytest.mark.django_db
class TestGenerateAllDemoData:
    """
    Тесты создания всех демо-данных одной командой.
    Tests for creating all demo data with a single command.
    """

    def test_create_all_demo_data(self) -> None:
        """
        Проверка создания всех демо-данных с флагом --all.
        Check creation of all demo data with the --all flag.
        """
        out = StringIO()
        call_command("generate_demo_data", "--all", stdout=out)

        assert CustomUser.objects.filter(email__endswith="@demo.teremok.local").exists()
        assert Table.objects.filter(name__startswith="Демо-").exists()
        assert Booking.objects.exists()


# ============================================
# Тесты очистки демо-данных
# ============================================
# Tests for cleaning demo data
# ============================================
@pytest.mark.django_db
class TestCleanDemoData:
    """
    Тесты очистки демо-данных.
    Tests for cleaning demo data.
    """

    def test_clean_demo_data(self) -> None:
        """
        Проверка очистки всех демо-данных.
        Check cleaning of all demo data.
        """
        out = StringIO()
        call_command("generate_demo_data", "--all", stdout=out)

        assert CustomUser.objects.filter(email__endswith="@demo.teremok.local").exists()
        assert Table.objects.filter(name__startswith="Демо-").exists()
        assert Booking.objects.exists()

        call_command("generate_demo_data", "--clean", stdout=out)

        assert not CustomUser.objects.filter(email__endswith="@demo.teremok.local").exists()
        assert not Table.objects.filter(name__startswith="Демо-").exists()
        assert not Booking.objects.filter(user__email__endswith="@demo.teremok.local").exists()

    def test_clean_demo_data_preserves_real_data(self) -> None:
        """
        Проверка, что очистка не удаляет реальные данные.
        Check that cleaning does not remove real data.
        """
        out = StringIO()
        # Создаём реального пользователя (без присваивания, чтобы flake8 не ругался)
        # Create a real user (without assignment to avoid flake8 warning)
        CustomUser.objects.create_user(
            email="real@example.com",
            password="RealPassword123!",
            first_name="Реальный",
            last_name="Пользователь",
            phone="+7 (900) 123-45-67",
        )

        # Создаём реальный стол (без присваивания)
        # Create a real table (without assignment)
        Table.objects.create(
            name="Реальный стол",
            capacity=4,
            zone=TableZone.MAIN_HALL,
        )

        call_command("generate_demo_data", "--all", stdout=out)
        call_command("generate_demo_data", "--clean", stdout=out)

        # Проверяем, что реальные данные сохранены
        # Check that real data is preserved
        assert CustomUser.objects.filter(email="real@example.com").exists()
        assert Table.objects.filter(name="Реальный стол").exists()
