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
from django.utils import timezone

from apps.bookings.models import Booking, BookingStatus, Table, TableZone
from apps.users.models import CustomUser


# ============================================
# Тесты модели Table
# ============================================
# Table model tests
# ============================================
@pytest.mark.django_db
class TestTableModel:
    def test_create_table(self) -> None:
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
        table_str = str(main_hall_table)
        assert "Стол 1" in table_str or "4" in table_str

    def test_table_zone_choices(self) -> None:
        assert TableZone.MAIN_HALL == "main_hall"
        assert TableZone.VIP_ROOM == "vip_room"
        assert TableZone.TERRACE == "terrace"

    def test_get_zone_css_class(self, main_hall_table: Table) -> None:
        css_class = main_hall_table.get_zone_css_class()
        assert css_class == "zone-main-hall"

    def test_get_zone_css_class_vip(self, vip_table: Table) -> None:
        css_class = vip_table.get_zone_css_class()
        assert css_class == "zone-vip-room"

    def test_get_zone_css_class_terrace(self, terrace_table: Table) -> None:
        css_class = terrace_table.get_zone_css_class()
        assert css_class == "zone-terrace"


# ============================================
# Тесты модели Booking
# ============================================
# Booking model tests
# ============================================
@pytest.mark.django_db
class TestBookingModel:
    def test_create_booking(self, test_user: CustomUser, main_hall_table: Table) -> None:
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
        booking_str = str(active_booking)
        assert "Стол 1" in booking_str or "testuser" in booking_str.lower()

    def test_booking_status_choices(self) -> None:
        assert BookingStatus.PENDING == "pending"
        assert BookingStatus.CONFIRMED == "confirmed"
        assert BookingStatus.CANCELLED == "cancelled"
        assert BookingStatus.COMPLETED == "completed"

    def test_booking_validation_guests_exceed_capacity(self, test_user: CustomUser, terrace_table: Table) -> None:
        tomorrow = date.today() + timedelta(days=1)
        booking = Booking(
            user=test_user,
            table=terrace_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=5,
        )
        with pytest.raises(ValidationError) as exc_info:
            booking.clean()
        assert "guests_count" in exc_info.value.message_dict

    def test_booking_validation_end_before_start(self, test_user: CustomUser, main_hall_table: Table) -> None:
        tomorrow = date.today() + timedelta(days=1)
        booking = Booking(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(16, 0),
            end_time=time(14, 0),
            guests_count=2,
        )
        with pytest.raises(ValidationError) as exc_info:
            booking.clean()
        assert "end_time" in exc_info.value.message_dict

    def test_booking_validation_overbooking(
        self, test_user: CustomUser, second_user: CustomUser, main_hall_table: Table
    ) -> None:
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
        overlapping_booking = Booking(
            user=second_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(15, 0),
            end_time=time(17, 0),
            guests_count=2,
        )
        with pytest.raises(ValidationError):
            overlapping_booking.clean()

    def test_booking_no_overbooking_different_times(
        self, test_user: CustomUser, second_user: CustomUser, main_hall_table: Table
    ) -> None:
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
        second_booking = Booking(
            user=second_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
        )
        second_booking.full_clean()
        second_booking.save()
        assert Booking.objects.filter(user=second_user).exists()

    def test_booking_no_overbooking_different_tables(
        self, test_user: CustomUser, main_hall_table: Table, vip_table: Table
    ) -> None:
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
        self, test_user: CustomUser, second_user: CustomUser, main_hall_table: Table
    ) -> None:
        tomorrow = date.today() + timedelta(days=1)
        Booking.objects.create(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
            status=BookingStatus.CANCELLED,
        )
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
    def test_booking_hall_requires_login(self, client: Client) -> None:
        url = reverse("bookings:booking_hall")
        response = client.get(url)
        assert response.status_code == 302
        assert "login" in response.url

    def test_booking_hall_accessible_for_authenticated_user(self, auth_client: Client) -> None:
        url = reverse("bookings:booking_hall")
        response = auth_client.get(url)
        assert response.status_code == 200

    def test_booking_hall_contains_zones(
        self, auth_client: Client, main_hall_table: Table, vip_table: Table, terrace_table: Table
    ) -> None:
        url = reverse("bookings:booking_hall")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert "tables_main_hall" in response.context
        assert "tables_vip_room" in response.context
        assert "tables_terrace" in response.context

    @patch("apps.bookings.views.send_booking_confirmation_email.delay")
    def test_create_booking_success(self, mock_task: object, auth_client: Client, main_hall_table: Table) -> None:
        url = reverse("bookings:booking_create")
        tomorrow = date.today() + timedelta(days=1)
        data = {
            "table": main_hall_table.id,
            "date": tomorrow.isoformat(),
            "start_time": "14:00",
            "guests_count": 2,
        }
        response = auth_client.post(url, data)
        assert response.status_code == 302
        assert Booking.objects.exists()
        mock_task.assert_called_once()

    def test_create_booking_requires_login(self, client: Client) -> None:
        url = reverse("bookings:booking_create")
        response = client.post(url, {})
        assert response.status_code == 302
        assert "login" in response.url

    def test_my_bookings_requires_login(self, client: Client) -> None:
        url = reverse("bookings:my_bookings")
        response = client.get(url)
        assert response.status_code == 302
        assert "login" in response.url

    def test_my_bookings_shows_user_bookings(self, auth_client: Client, active_booking: Booking) -> None:
        url = reverse("bookings:my_bookings")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert active_booking in response.context["bookings"]

    @patch("apps.bookings.views.send_booking_cancellation_email.delay")
    def test_cancel_booking_success(self, mock_task: object, auth_client: Client, active_booking: Booking) -> None:
        url = reverse("bookings:cancel_booking", args=[active_booking.pk])
        response = auth_client.post(url)
        assert response.status_code == 302
        active_booking.refresh_from_db()
        assert active_booking.status == BookingStatus.CANCELLED
        mock_task.assert_called_once()

    def test_cancel_booking_of_another_user_fails(
        self, auth_client: Client, admin_user: CustomUser, main_hall_table: Table
    ) -> None:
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
        url = reverse("bookings:cancel_booking", args=[other_booking.pk])
        response = auth_client.post(url)
        assert response.status_code == 302
        other_booking.refresh_from_db()
        assert other_booking.status == BookingStatus.CONFIRMED


# ============================================
# Тесты API для получения занятых слотов
# ============================================
# API tests for getting booked slots
# ============================================
@pytest.mark.django_db
class TestBookedSlotsAPI:
    def test_api_returns_empty_for_no_bookings(self, client: Client, main_hall_table: Table) -> None:
        tomorrow = date.today() + timedelta(days=1)
        url = f'{reverse("bookings:api_booked_slots")}?table_id={main_hall_table.id}&date={tomorrow.isoformat()}'
        response = client.get(url)
        assert response.status_code == 200
        data = response.json()
        assert data["booked_slots"] == []

    def test_api_returns_booked_slots(self, client: Client, active_booking: Booking) -> None:
        url = f'{reverse("bookings:api_booked_slots")}?table_id={active_booking.table.id}&date={active_booking.date.isoformat()}'
        response = client.get(url)
        assert response.status_code == 200
        data = response.json()
        assert len(data["booked_slots"]) > 0

    def test_api_missing_parameters(self, client: Client) -> None:
        url = reverse("bookings:api_booked_slots")
        response = client.get(url)
        assert response.status_code == 400

    def test_api_invalid_date_format(self, client: Client, main_hall_table: Table) -> None:
        url = f'{reverse("bookings:api_booked_slots")}?table_id={main_hall_table.id}&date=invalid-date'
        response = client.get(url)
        assert response.status_code == 400


# ============================================
# Тесты формы бронирования (BookingForm)
# ============================================
# BookingForm tests
# ============================================
@pytest.mark.django_db
class TestBookingForm:
    def test_form_missing_start_time(self, main_hall_table: Table) -> None:
        from apps.bookings.forms import BookingForm

        tomorrow = date.today() + timedelta(days=1)
        data = {
            "table": main_hall_table.id,
            "date": tomorrow.isoformat(),
            "start_time": "",
            "guests_count": 2,
        }
        form = BookingForm(data=data)
        assert not form.is_valid()
        assert "start_time" in form.errors

    def test_form_missing_date(self, main_hall_table: Table) -> None:
        from apps.bookings.forms import BookingForm

        data = {
            "table": main_hall_table.id,
            "date": "",
            "start_time": "14:00",
            "guests_count": 2,
        }
        form = BookingForm(data=data)
        assert not form.is_valid()
        assert "date" in form.errors

    def test_form_past_time_today(self, main_hall_table: Table) -> None:
        from apps.bookings.forms import BookingForm

        today = date.today()
        data = {
            "table": main_hall_table.id,
            "date": today.isoformat(),
            "start_time": "10:00",
            "guests_count": 2,
        }
        form = BookingForm(data=data)
        if timezone.now().time() > time(10, 0):
            assert not form.is_valid()
            assert "start_time" in form.errors

    def test_form_valid_data_calculates_end_time(self, main_hall_table: Table) -> None:
        from apps.bookings.forms import BookingForm

        tomorrow = date.today() + timedelta(days=1)
        data = {
            "table": main_hall_table.id,
            "date": tomorrow.isoformat(),
            "start_time": "14:00",
            "guests_count": 2,
        }
        form = BookingForm(data=data)
        assert form.is_valid()
        assert form.cleaned_data["end_time"] == time(16, 0)


# ============================================
# Тесты Celery задач
# ============================================
# Celery tasks tests
# ============================================
@pytest.mark.django_db
class TestCeleryTasks:
    @patch("apps.bookings.tasks.send_mail")
    def test_send_booking_confirmation_email(
        self, mock_send_mail: object, test_user: CustomUser, main_hall_table: Table
    ) -> None:
        from apps.bookings.tasks import send_booking_confirmation_email

        send_booking_confirmation_email(
            booking_id=1,
            user_email=test_user.email,
            table_name=main_hall_table.name,
            date="2026-12-30",
            time="14:00",
        )

        mock_send_mail.assert_called_once()
        call_args = mock_send_mail.call_args
        assert test_user.email in call_args.kwargs["recipient_list"]
        assert "Подтверждение бронирования" in call_args.kwargs["subject"]

    @patch("apps.bookings.tasks.send_mail")
    def test_send_booking_cancellation_email(
        self, mock_send_mail: object, test_user: CustomUser, main_hall_table: Table
    ) -> None:
        from apps.bookings.tasks import send_booking_cancellation_email

        send_booking_cancellation_email(
            user_email=test_user.email,
            table_name=main_hall_table.name,
            date="2026-12-30",
            time="14:00",
        )

        mock_send_mail.assert_called_once()
        call_args = mock_send_mail.call_args
        assert test_user.email in call_args.kwargs["recipient_list"]
        assert "Отмена бронирования" in call_args.kwargs["subject"]


# ============================================
# Тесты для покрытия form_invalid в BookingCreateView
# ============================================
# Tests for covering form_invalid in BookingCreateView
# ============================================
@pytest.mark.django_db
class TestBookingCreateViewFormInvalid:
    def test_create_booking_with_invalid_data(self, auth_client: Client, main_hall_table: Table) -> None:
        url = reverse("bookings:booking_create")
        tomorrow = date.today() + timedelta(days=1)
        data = {
            "table": main_hall_table.id,
            "date": tomorrow.isoformat(),
            "start_time": "14:00",
            "guests_count": 100,
        }
        response = auth_client.post(url, data)
        assert response.status_code == 200


# ============================================
# Тесты для покрытия ветки "нельзя отменить" в BookingCancelView
# ============================================
# Tests for covering "cannot cancel" branch in BookingCancelView
# ============================================
@pytest.mark.django_db
class TestBookingCancelViewCannotCancel:
    def test_cancel_already_cancelled_booking(
        self, auth_client: Client, test_user: CustomUser, main_hall_table: Table
    ) -> None:
        tomorrow = date.today() + timedelta(days=1)
        booking = Booking.objects.create(
            user=test_user,
            table=main_hall_table,
            date=tomorrow,
            start_time=time(14, 0),
            end_time=time(16, 0),
            guests_count=2,
            status=BookingStatus.CANCELLED,
        )
        url = reverse("bookings:cancel_booking", args=[booking.pk])
        response = auth_client.post(url)
        assert response.status_code == 302
        booking.refresh_from_db()
        assert booking.status == BookingStatus.CANCELLED
