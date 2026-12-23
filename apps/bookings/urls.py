# ============================================
# Маршруты (URLs) приложения bookings
# ============================================
# URL routes for the bookings application
# ============================================
from django.urls import path

from .views import (
    BookingCancelView,
    BookingCreateView,
    BookingHallView,
    BookingSuccessView,
    UserBookingsView,
    get_booked_slots_api,
)

# ============================================
# Пространство имён для URL приложения
# ============================================
# Namespace for the application URLs
# ============================================
app_name = "bookings"

# ============================================
# Список маршрутов
# ============================================
# List of routes
# ============================================
urlpatterns = [
    # Интерактивная схема зала / Interactive hall layout
    path("", BookingHallView.as_view(), name="booking_hall"),
    # Создание бронирования / Create booking
    path("create/", BookingCreateView.as_view(), name="booking_create"),
    # Страница успешного бронирования / Successful booking page
    path("success/", BookingSuccessView.as_view(), name="booking_success"),
    # API: получение занятых слотов / API: get booked slots
    path("api/booked-slots/", get_booked_slots_api, name="api_booked_slots"),
    # Мои бронирования / My bookings
    path("my-bookings/", UserBookingsView.as_view(), name="my_bookings"),
    # Отмена бронирования / Cancel booking
    path("cancel/<int:pk>/", BookingCancelView.as_view(), name="cancel_booking"),
]
