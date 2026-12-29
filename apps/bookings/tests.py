# ============================================
# Тесты приложения bookings
# ============================================
# Tests for the bookings application
# ============================================
from datetime import date, time, timedelta
from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.test import Client
from django.urls import reverse

from apps.bookings.models import Booking, BookingStatus, Table, TableZone
from apps.users.models import CustomUser


# ============================================
# Тесты модели Table
# ============================================
# Table model tests
# ============================================
@pytest.mark.django_db
class TestTableModel:
    """
    Тесты модели стола.
    Tests for the table model.
    """

    def test_create_table(self) -> None:
        """
        Проверка создания стола.
        Check table creation.
        """
        table = Table.objects.create(
            name="Тестовый стол",
            capacity=4,
            zone=TableZone.MAIN_HALL,
            location="У окна",
        )
        assert table.name == "Тестовый стол"
        assert table.capacity == 4
        assert table.zone == TableZone.MAIN_HALL
        assert table.is_active is True

    def test_table_str_method(self, main_hall_table: Table) -> None:
        """
        Проверка строкового представления стола.
        Check the string representation of the table.
        """
        table_str = str(main_hall_table)
        assert "Стол 1" in table_str
        assert "4" in table_str

    def test_table_zone_choices(self) -> None:
        """
        Проверка корректности выбора зоны.
        Check the correctness of zone selection.
        """
        assert TableZone.MAIN_HALL == "main_hall"
        assert TableZone.VIP_ROOM == "vip_room"
        assert TableZone.TERRACE == "terrace"

    def test_get_zone_css_class(self, main_hall_table: Table) -> None:
        """
        Проверка получения CSS-класса для зоны.
        Check getting CSS class for zone.
        """
        css_class = main_hall_table.get_zone_css_class()
        assert css_class == "zone-main-hall"

    def test_get_zone_css_class_vip(self, vip_table: Table) -> None:
        """
        Проверка CSS-класса для VIP-зоны.
        Check CSS class for VIP zone.
        """
        css_class = vip_table.get_zone_css_class()
        assert css_class == "zone-vip-room"

    def test_get_zone_css_class_terrace(self, terrace_table: Table) -> None:
        """
        Проверка CSS-класса для веранды.
        Check CSS class for terrace.
        """
        css_class = terrace_table.get_zone_css_class()
        assert css_class == "zone-terrace"


# ============================================
# Тесты модели Booking
# ============================================
# Booking model tests
# ============================================
@pytest.mark.django_db
class TestBookingModel:
    """
    Тесты модели бронирования.
    Tests for the booking model.
    """

    def test_create_booking(self, test_user: CustomUser, main_hall_table: Table) -> None:
        """
        Проверка создания бронирования.
        Check booking creation.
        """
        tomorrow = date.today() + timedelta(days=1)
        booking = Booking.objects.create(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=3,
        )
        assert booking.user == test_user
        assert booking.table == main_hall_table
        assert booking.status == BookingStatus.PENDING
        assert booking.guests_count == 3

    def test_booking_str_method(self, active_booking: Booking) -> None:
        """
        Проверка строкового представления бронирования.
        Check the string representation of the booking.
        """
        booking_str = str(active_booking)
        assert "Стол 1" in booking_str or "testuser" in booking_str.lower()

    def test_booking_status_choices(self) -> None:
        """
        Проверка корректности выбора статуса.
        Check the correctness of status selection.
        """
        assert BookingStatus.PENDING == "pending"
        assert BookingStatus.CONFIRMED == "confirmed"
        assert BookingStatus.CANCELLED == "cancelled"
        assert BookingStatus.COMPLETED == "completed"

    def test_booking_validation_guests_exceed_capacity(self, test_user: CustomUser, terrace_table: Table) -> None:
        """
        Проверка: количество гостей не превышает вместимость стола.
        Check: guests count does not exceed table capacity.
        """
        tomorrow = date.today() + timedelta(days=1)
        booking = Booking(
            user=test_user,
            table=terrace_table,  # вместимость 2
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=5,  # больше вместимости
        )
        with pytest.raises(ValidationError) as exc_info:
            booking.clean()
        assert "guests_count" in exc_info.value.message_dict

    def test_booking_validation_end_before_start(self, test_user: CustomUser, main_hall_table: Table) -> None:
        """
        Проверка: время окончания должно быть позже времени начала.
        Check: end time must be after start time.
        """
        tomorrow = date.today() + timedelta(days=1)
        booking = Booking(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(16, 0),
            end_time=time(14, 0),  # раньше начала
            guests_count=2,
        )
        with pytest.raises(ValidationError) as exc_info:
            booking.clean()
        assert "end_time" in exc_info.value.message_dict

    def test_booking_validation_overbooking(
        self,
        test_user: CustomUser,
        second_user: CustomUser,
        main_hall_table: Table,
    ) -> None:
        """
        Проверка защиты от овербукинга.
        Check overbooking protection.
        """
        tomorrow = date.today() + timedelta(days=1)

        # Создаём первое бронирование
        # Create the first booking
        Booking.objects.create(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
            status=BookingStatus.CONFIRMED,
        )

        # Пытаемся создать пересекающееся бронирование
        # Try to create an overlapping booking
        overlapping_booking = Booking(
            user=second_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(15, 0),  # пересекается с первым
            end_time=time(17, 0),
            guests_count=2,
        )
        with pytest.raises(ValidationError):
            overlapping_booking.clean()

    def test_booking_no_overbooking_different_times(
        self,
        test_user: CustomUser,
        second_user: CustomUser,
        main_hall_table: Table,
    ) -> None:
        """
        Проверка: бронирования в разное время не конфликтуют.
        Check: bookings at different times do not conflict.
        """
        tomorrow = date.today() + timedelta(days=1)

        Booking.objects.create(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(10, 0),
            end_time=time(12, 0),
            guests_count=2,
            status=BookingStatus.CONFIRMED,
        )

        # Второе бронирование в другое время — должно пройти
        # Second booking at a different time — should pass
        second_booking = Booking(
            user=second_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
        )
        second_booking.full_clean()  # Не должно вызвать ошибку
        second_booking.save()
        assert Booking.objects.filter(user=second_user).exists()

    def test_booking_no_overbooking_different_tables(
        self,
        test_user: CustomUser,
        main_hall_table: Table,
        vip_table: Table,
    ) -> None:
        """
        Проверка: бронирования на разные столы в одно время не конфликтуют.
        Check: bookings for different tables at the same time do not conflict.
        """
        tomorrow = date.today() + timedelta(days=1)

        Booking.objects.create(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
            status=BookingStatus.CONFIRMED,
        )

        # Бронирование на другой стол в то же время — должно пройти
        # Booking for another table at the same time — should pass
        second_booking = Booking(
            user=test_user,
            table=vip_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=4,
        )
        second_booking.full_clean()
        second_booking.save()
        assert Booking.objects.filter(table=vip_table).exists()

    def test_cancelled_booking_does_not_block(
        self,
        test_user: CustomUser,
        second_user: CustomUser,
        main_hall_table: Table,
    ) -> None:
        """
        Проверка: отменённое бронирование не блокирует новое.
        Check: cancelled booking does not block a new one.
        """
        tomorrow = date.today() + timedelta(days=1)

        Booking.objects.create(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
            status=BookingStatus.CANCELLED,  # отменено
        )

        # Новое бронирование должно пройти
        # New booking should pass
        new_booking = Booking(
            user=second_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
        )
        new_booking.full_clean()
        new_booking.save()
        assert Booking.objects.filter(user=second_user).exists()


# ============================================
# Тесты представлений бронирований
# ============================================
# Booking views tests
# ============================================
@pytest.mark.django_db
class TestBookingViews:
    """
    Тесты представлений приложения bookings.
    Tests for the bookings application views.
    """

    def test_booking_hall_requires_login(self, client: Client) -> None:
        """
        Проверка, что страница бронирования требует авторизации.
        Check that the booking page requires authentication.
        """
        url = reverse("bookings:booking_hall")
        response = client.get(url)
        assert response.status_code == 302
        assert "login" in response.url

    def test_booking_hall_accessible_for_authenticated_user(self, auth_client: Client) -> None:
        """
        Проверка доступности страницы бронирования для авторизованного пользователя.
        Check booking page accessibility for an authenticated user.
        """
        url = reverse("bookings:booking_hall")
        response = auth_client.get(url)
        assert response.status_code == 200

    def test_booking_hall_contains_zones(
        self,
        auth_client: Client,
        main_hall_table: Table,
        vip_table: Table,
        terrace_table: Table,
    ) -> None:
        """
        Проверка, что на странице отображаются все зоны.
        Check that all zones are displayed on the page.
        """
        url = reverse("bookings:booking_hall")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert "tables_main_hall" in response.context
        assert "tables_vip_room" in response.context
        assert "tables_terrace" in response.context

    @patch("apps.bookings.views.send_booking_confirmation_email.delay")
    def test_create_booking_success(
        self,
        mock_task: object,
        auth_client: Client,
        main_hall_table: Table,
    ) -> None:
        """
        Проверка успешного создания бронирования.
        Check successful booking creation.
        """
        url = reverse("bookings:booking_create")
        tomorrow = date.today() + timedelta(days=1)
        data = {
            "table": main_hall_table.id,
            "date": tomorrow.isoformat(),
            "start_time": "14:00",
            "end_time": "16:00",
            "guests_count": 2,
        }
        response = auth_client.post(url, data)
        # После успешного создания должен быть редирект
        # After successful creation, there should be a redirect
        assert response.status_code == 302
        assert Booking.objects.exists()
        # Задача Celery должна быть вызвана
        # Celery task should be called
        mock_task.assert_called_once()

    def test_create_booking_requires_login(self, client: Client) -> None:
        """
        Проверка, что создание брони требует авторизации.
        Check that creating a booking requires authentication.
        """
        url = reverse("bookings:booking_create")
        response = client.post(url, {})
        assert response.status_code == 302
        assert "login" in response.url

    def test_my_bookings_requires_login(self, client: Client) -> None:
        """
        Проверка, что список броней требует авторизации.
        Check that the bookings list requires authentication.
        """
        url = reverse("bookings:my_bookings")
        response = client.get(url)
        assert response.status_code == 302
        assert "login" in response.url

    def test_my_bookings_shows_user_bookings(self, auth_client: Client, active_booking: Booking) -> None:
        """
        Проверка, что пользователь видит только свои бронирования.
        Check that the user sees only their own bookings.
        """
        url = reverse("bookings:my_bookings")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert active_booking in response.context["bookings"]

    @patch("apps.bookings.views.send_booking_cancellation_email.delay")
    def test_cancel_booking_success(
        self,
        mock_task: object,
        auth_client: Client,
        active_booking: Booking,
    ) -> None:
        """
        Проверка успешной отмены бронирования.
        Check successful booking cancellation.
        """
        url = reverse("bookings:booking_cancel", args=[active_booking.pk])
        response = auth_client.post(url)
        assert response.status_code == 302
        active_booking.refresh_from_db()
        assert active_booking.status == BookingStatus.CANCELLED
        # Задача Celery должна быть вызвана
        # Celery task should be called
        mock_task.assert_called_once()

    def test_cancel_booking_of_another_user_fails(
        self,
        auth_client: Client,
        admin_user: CustomUser,
        main_hall_table: Table,
    ) -> None:
        """
        Проверка, что пользователь не может отменить чужую бронь.
        Check that a user cannot cancel another user's booking.
        """
        tomorrow = date.today() + timedelta(days=1)
        other_booking = Booking.objects.create(
            user=admin_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
            status=BookingStatus.CONFIRMED,
        )
        url = reverse("bookings:booking_cancel", args=[other_booking.pk])
        response = auth_client.post(url)
        assert response.status_code == 302
        other_booking.refresh_from_db()
        # Бронь не должна быть отменена
        # Booking should not be cancelled
        assert other_booking.status == BookingStatus.CONFIRMED


# ============================================
# Тесты API для получения занятых слотов
# ============================================
# API tests for getting booked slots
# ============================================
@pytest.mark.django_db
class TestBookedSlotsAPI:
    """
    Тесты API для получения занятых временных слотов.
    Tests for the API to get booked time slots.
    """

    def test_api_returns_empty_for_no_bookings(self, client: Client, main_hall_table: Table) -> None:
        """
        Проверка, что API возвращает пустой список при отсутствии броней.
        Check that the API returns an empty list when there are no bookings.
        """
        tomorrow = date.today() + timedelta(days=1)
        url = f'{reverse("bookings:booked_slots_api")}' f"?table_id={main_hall_table.id}&date={tomorrow.isoformat()}"
        response = client.get(url)
        assert response.status_code == 200
        data = response.json()
        assert data["booked_slots"] == []

    def test_api_returns_booked_slots(self, client: Client, active_booking: Booking) -> None:
        """
        Проверка, что API возвращает занятые слоты.
        Check that the API returns booked slots.
        """
        url = (
            f'{reverse("bookings:booked_slots_api")}'
            f"?table_id={active_booking.table.id}&date={active_booking.date.isoformat()}"
        )
        response = client.get(url)
        assert response.status_code == 200
        data = response.json()
        assert len(data["booked_slots"]) > 0

    def test_api_missing_parameters(self, client: Client) -> None:
        """
        Проверка, что API возвращает ошибку при отсутствии параметров.
        Check that the API returns an error when parameters are missing.
        """
        url = reverse("bookings:booked_slots_api")
        response = client.get(url)
        assert response.status_code == 400

    def test_api_invalid_date_format(self, client: Client, main_hall_table: Table) -> None:
        """
        Проверка, что API возвращает ошибку при некорректном формате даты.
        Check that the API returns an error for invalid date format.
        """
        url = f'{reverse("bookings:booked_slots_api")}' f"?table_id={main_hall_table.id}&date=invalid-date"
        response = client.get(url)
        assert response.status_code == 400
