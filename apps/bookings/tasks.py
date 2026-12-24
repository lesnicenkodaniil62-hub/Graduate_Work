# ============================================
# Асинхронные задачи Celery для приложения bookings
# ============================================
# Asynchronous Celery tasks for the bookings application
# ============================================
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


# ============================================
# Задача отправки уведомления о создании брони
# ============================================
# Task to send booking creation notification
# ============================================
@shared_task
def send_booking_confirmation_email(booking_id: int, user_email: str, table_name: str, date: str, time: str):
    """
    Отправляет email-подтверждение пользователю о успешном бронировании.
    Sends an email confirmation to the user about successful booking.
    """
    subject = "Подтверждение бронирования в ресторане «Теремок»"
    message = (
        f"Здравствуйте!\n\n"
        f"Ваше бронирование успешно создано.\n"
        f"Стол: {table_name}\n"
        f"Дата: {date}\n"
        f"Время: {time}\n\n"
        f"Мы ждём вас в гости!\n"
        f"С уважением, команда ресторана «Теремок»."
    )

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Ошибка отправки email подтверждения: {e}")


# ============================================
# Задача отправки уведомления об отмене брони
# ============================================
# Task to send booking cancellation notification
# ============================================
@shared_task
def send_booking_cancellation_email(user_email: str, table_name: str, date: str, time: str):
    """
    Отправляет email-уведомление пользователю об отмене бронирования.
    Sends an email notification to the user about booking cancellation.
    """
    subject = "Отмена бронирования в ресторане «Теремок»"
    message = (
        f"Здравствуйте!\n\n"
        f"Ваше бронирование было отменено.\n"
        f"Стол: {table_name}\n"
        f"Дата: {date}\n"
        f"Время: {time}\n\n"
        f"Если это была ошибка, пожалуйста, свяжитесь с нами.\n"
        f"С уважением, команда ресторана «Теремок»."
    )

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Ошибка отправки email об отмене: {e}")
