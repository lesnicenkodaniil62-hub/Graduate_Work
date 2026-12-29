# ============================================
# Базовые фикстуры для тестов проекта
# ============================================
# Base fixtures for project tests
# ============================================
from datetime import date, time, timedelta
from typing import Any

import pytest
from django.test import Client

from apps.bookings.models import Booking, BookingStatus, Table, TableZone
from apps.users.models import CustomUser


# ============================================
# Фикстура клиента
# ============================================
# Client fixture
# ============================================
@pytest.fixture
def client() -> Client:
    """
    Возвращает экземпляр тестового клиента Django.
    Returns an instance of the Django test client.
    """
    return Client()


# ============================================
# Фикстура тестового пользователя
# ============================================
# Test user fixture
# ============================================
@pytest.fixture
def test_user(db: Any) -> CustomUser:
    """
    Создаёт и возвращает тестового пользователя.
    Creates and returns a test user.
    """
    user = CustomUser.objects.create_user(
        email="testuser@example.com",
        password="TestPassword123!",
        first_name="Иван",
        last_name="Иванов",
        phone="+79001234567",
    )
    return user


# ============================================
# Фикстура администратора
# ============================================
# Admin user fixture
# ============================================
@pytest.fixture
def admin_user(db: Any) -> CustomUser:
    """
    Создаёт и возвращает пользователя с правами администратора.
    Creates and returns a user with admin privileges.
    """
    user = CustomUser.objects.create_superuser(
        email="admin@example.com",
        password="AdminPassword123!",
        first_name="Админ",
        last_name="Админов",
        phone="+79007654321",
    )
    return user


# ============================================
# Фикстура второго пользователя
# ============================================
# Second user fixture
# ============================================
@pytest.fixture
def second_user(db: Any) -> CustomUser:
    """
    Создаёт второго тестового пользователя для проверки изоляции данных.
    Creates a second test user to verify data isolation.
    """
    user = CustomUser.objects.create_user(
        email="second@example.com",
        password="SecondPassword123!",
        first_name="Пётр",
        last_name="Петров",
        phone="+79001112233",
    )
    return user


# ============================================
# Фикстура стола в основном зале
# ============================================
# Main hall table fixture
# ============================================
@pytest.fixture
def main_hall_table(db: Any) -> Table:
    """
    Создаёт стол в основном зале.
    Creates a table in the main hall.
    """
    return Table.objects.create(
        name="Стол 1",
        capacity=4,
        zone=TableZone.MAIN_HALL,
        location="У окна",
        position_x=20,
        position_y=25,
        is_active=True,
    )


# ============================================
# Фикстура VIP-стола
# ============================================
# VIP table fixture
# ============================================
@pytest.fixture
def vip_table(db: Any) -> Table:
    """
    Создаёт VIP-стол.
    Creates a VIP table.
    """
    return Table.objects.create(
        name="VIP-1",
        capacity=8,
        zone=TableZone.VIP_ROOM,
        location="Приватная зона",
        position_x=30,
        position_y=35,
        is_active=True,
    )


# ============================================
# Фикстура стола на веранде
# ============================================
# Terrace table fixture
# ============================================
@pytest.fixture
def terrace_table(db: Any) -> Table:
    """
    Создаёт стол на веранде.
    Creates a table on the terrace.
    """
    return Table.objects.create(
        name="Терраса-1",
        capacity=2,
        zone=TableZone.TERRACE,
        location="У входа",
        position_x=25,
        position_y=30,
        is_active=True,
    )


# ============================================
# Фикстура активного бронирования
# ============================================
# Active booking fixture
# ============================================
@pytest.fixture
def active_booking(db: Any, test_user: CustomUser, main_hall_table: Table) -> Booking:
    """
    Создаёт активное бронирование на завтра.
    Creates an active booking for tomorrow.
    """
    tomorrow = date.today() + timedelta(days=1)
    return Booking.objects.create(
        user=test_user,
        table=main_hall_table,
        date=tomorrow,
        start_time=time(14, 0),
        end_time=time(16, 0),
        guests_count=3,
        status=BookingStatus.CONFIRMED,
    )


# ============================================
# Фикстура авторизованного клиента
# ============================================
# Authenticated client fixture
# ============================================
@pytest.fixture
def auth_client(client: Client, test_user: CustomUser) -> Client:
    """
    Возвращает клиент, авторизованный под тестовым пользователем.
    Returns a client authenticated as the test user.
    """
    client.force_login(test_user)
    return client
