# ============================================
# Валидаторы проекта
# ============================================
# Project validators
# ============================================
import re

from django.core.exceptions import ValidationError


# ============================================
# Валидатор российского номера телефона
# ============================================
# Russian phone number validator
# ============================================
def validate_russian_phone(value: str) -> None:
    """
    Проверяет, что номер телефона соответствует российскому формату.
    Checks that the phone number matches the Russian format.

    Допустимый формат: +7 (XXX) XXX-XX-XX
    Allowed format: +7 (XXX) XXX-XX-XX
    """
    pattern = r"^\+7 \(\d{3}\) \d{3}-\d{2}-\d{2}$"
    if not re.match(pattern, value):
        raise ValidationError(
            "Введите номер в формате: +7 (XXX) XXX-XX-XX / " "Enter the number in the format: +7 (XXX) XXX-XX-XX"
        )
