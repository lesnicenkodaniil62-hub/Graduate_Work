# ============================================
# Представления (views) приложения bookings
# ============================================
# Views for the bookings application
# ============================================
from datetime import datetime
from typing import cast

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, ListView, TemplateView, View

from apps.users.models import CustomUser

from .forms import BookingForm
from .models import Booking, BookingStatus, Table
from .tasks import send_booking_cancellation_email, send_booking_confirmation_email


# ============================================
# Страница бронирования с интерактивной схемой зала
# ============================================
# Booking page with interactive hall layout
# ============================================
class BookingHallView(LoginRequiredMixin, TemplateView):
    """
    Страница с интерактивной схемой зала для бронирования.
    Page with interactive hall layout for booking.
    """

    template_name = "bookings/booking_hall.html"
    login_url = "users:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["tables"] = Table.objects.filter(is_active=True)
        context["booking_form"] = BookingForm()
        context["default_date"] = timezone.now().date().isoformat()
        return context


# ============================================
# API: Получение занятых временных слотов для стола на дату
# ============================================
# API: Get booked time slots for a table on a date
# ============================================
def get_booked_slots_api(request):
    """
    API endpoint для получения занятых слотов.
    API endpoint to get booked slots.
    """
    table_id = request.GET.get("table_id")
    date_str = request.GET.get("date")

    if not table_id or not date_str:
        return JsonResponse({"error": "Missing parameters"}, status=400)

    try:
        date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse({"error": "Invalid date format"}, status=400)

    # Получаем все активные брони для этого стола на эту дату
    # Get all active bookings for this table on this date
    bookings = Booking.objects.filter(
        table_id=table_id, date=date, status__in=[BookingStatus.PENDING, BookingStatus.CONFIRMED]
    )

    # Формируем список занятых слотов
    # Form a list of booked slots
    booked_slots = []
    for booking in bookings:
        booked_slots.append(
            {
                "start_time": booking.start_time.strftime("%H:%M"),
                "end_time": booking.end_time.strftime("%H:%M"),
            }
        )

    return JsonResponse({"booked_slots": booked_slots})


# ============================================
# Создание бронирования
# ============================================
# Creating a booking
# ============================================
class BookingCreateView(LoginRequiredMixin, CreateView):
    """
    Представление для создания бронирования.
    View for creating a booking.
    """

    model = Booking
    form_class = BookingForm
    template_name = "bookings/booking_form.html"
    success_url = reverse_lazy("bookings:booking_success")
    login_url = "users:login"

    def form_valid(self, form):
        """
        Обработка успешного создания брони.
        Handling successful booking creation.
        """
        form.instance.user = self.request.user
        response = super().form_valid(form)

        # self.object гарантированно не None после вызова super().form_valid()
        # self.object is guaranteed to be not None after super().form_valid()
        booking = self.object
        if booking is not None:
            messages.success(
                self.request,
                f"Бронирование создано! Стол {booking.table.name} " f"на {booking.date} в {booking.start_time}.",
            )

            # ============================================
            # Запуск асинхронной задачи отправки email
            # ============================================
            # Launch asynchronous email sending task
            # ============================================
            send_booking_confirmation_email.delay(
                booking_id=booking.pk,
                user_email=booking.user.email,
                table_name=booking.table.name,
                date=str(booking.date),
                time=str(booking.start_time),
            )
        return response

    def form_invalid(self, form):
        """
        Обработка ошибок валидации.
        Handling validation errors.
        """
        messages.error(self.request, "Не удалось создать бронирование. Проверьте данные.")
        return super().form_invalid(form)


# ============================================
# Страница успешного бронирования
# ============================================
# Successful booking page
# ============================================
class BookingSuccessView(LoginRequiredMixin, TemplateView):
    """
    Страница подтверждения успешного бронирования.
    Confirmation page for successful booking.
    """

    template_name = "bookings/booking_success.html"
    login_url = "users:login"


# ============================================
# Список бронирований пользователя
# ============================================
# User bookings list
# ============================================
class UserBookingsView(LoginRequiredMixin, ListView):
    """
    Представление для просмотра списка бронирований пользователя.
    View for viewing the user's list of bookings.
    """

    model = Booking
    template_name = "bookings/my_bookings.html"
    context_object_name = "bookings"
    login_url = "users:login"

    def get_queryset(self):
        """
        Возвращает только бронирования текущего пользователя, отсортированные по дате.
        Returns only the current user's bookings, sorted by date.
        """
        # Явное приведение типа: LoginRequiredMixin гарантирует аутентификацию
        # Explicit type casting: LoginRequiredMixin guarantees authentication
        user = cast(CustomUser, self.request.user)
        return Booking.objects.filter(user=user).order_by("-date", "-start_time")


# ============================================
# Отмена бронирования
# ============================================
# Booking cancellation
# ============================================
class BookingCancelView(LoginRequiredMixin, View):
    """
    Представление для отмены бронирования пользователем.
    View for canceling a booking by the user.
    """

    login_url = "users:login"

    def post(self, request, pk: int):
        """
        Обработка POST-запроса на отмену брони.
        Handling POST request for booking cancellation.
        """
        # Явное приведение типа: LoginRequiredMixin гарантирует аутентификацию
        # Explicit type casting: LoginRequiredMixin guarantees authentication
        user = cast(CustomUser, request.user)

        try:
            booking = Booking.objects.get(pk=pk, user=user)
            if booking.status in [BookingStatus.PENDING, BookingStatus.CONFIRMED]:
                booking.status = BookingStatus.CANCELLED
                booking.save()
                messages.success(request, "Бронирование успешно отменено.")

                # ============================================
                # Запуск асинхронной задачи отправки email
                # ============================================
                # Launch asynchronous email sending task
                # ============================================
                send_booking_cancellation_email.delay(
                    user_email=booking.user.email,
                    table_name=booking.table.name,
                    date=str(booking.date),
                    time=str(booking.start_time),
                )
            else:
                messages.error(request, "Это бронирование нельзя отменить.")
        except Booking.DoesNotExist:
            messages.error(request, "Бронирование не найдено.")

        return redirect("bookings:my_bookings")
