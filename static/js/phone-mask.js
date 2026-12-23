// ============================================
// Маска для поля ввода телефона
// ============================================
// Phone input mask
// ============================================
/**
 * Простая маска для российского номера телефона.
 * Формат: +7 (XXX) XXX-XX-XX
 *
 * A simple mask for Russian phone numbers.
 * Format: +7 (XXX) XXX-XX-XX
 */
document.addEventListener('DOMContentLoaded', function () {
    // ============================================
    // Находим все поля с классом phone-mask
    // ============================================
    // Find all fields with the phone-mask class
    // ============================================
    const phoneInputs = document.querySelectorAll('.phone-mask');

    phoneInputs.forEach(function (input) {
        input.addEventListener('input', function (e) {
            let value = e.target.value.replace(/\D/g, '');

            // ============================================
            // Если номер начинается с 8, заменяем на 7
            // ============================================
            // If the number starts with 8, replace it with 7
            // ============================================
            if (value.startsWith('8')) {
                value = '7' + value.slice(1);
            }

            // ============================================
            // Если номер не начинается с 7, добавляем 7
            // ============================================
            // If the number doesn't start with 7, add 7
            // ============================================
            if (!value.startsWith('7') && value.length > 0) {
                value = '7' + value;
            }

            // ============================================
            // Ограничиваем длину до 11 цифр
            // ============================================
            // Limit length to 11 digits
            // ============================================
            value = value.slice(0, 11);

            // ============================================
            // Форматирование номера
            // ============================================
            // Number formatting
            // ============================================
            let formatted = '';
            if (value.length > 0) {
                formatted = '+7';
            }
            if (value.length > 1) {
                formatted += ' (' + value.slice(1, 4);
            }
            if (value.length >= 5) {
                formatted += ') ' + value.slice(4, 7);
            }
            if (value.length >= 8) {
                formatted += '-' + value.slice(7, 9);
            }
            if (value.length >= 10) {
                formatted += '-' + value.slice(9, 11);
            }

            e.target.value = formatted;
        });

        // ============================================
        // Обработка фокуса — добавляем префикс +7
        // ============================================
        // Focus handling — add +7 prefix
        // ============================================
        input.addEventListener('focus', function (e) {
            if (!e.target.value) {
                e.target.value = '+7';
            }
        });

        // ============================================
        // Обработка потери фокуса — очищаем, если только +7
        // ============================================
        // Blur handling — clear if only +7
        // ============================================
        input.addEventListener('blur', function (e) {
            if (e.target.value === '+7') {
                e.target.value = '';
            }
        });
    });
});