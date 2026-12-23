# ============================================
# Маршруты (URLs) приложения bookings
# ============================================
# URL routes for the bookings application
# ============================================
from django.urls import path

from .views import BookingCreateView, BookingHallView, BookingSuccessView, get_booked_slots_api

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
]
