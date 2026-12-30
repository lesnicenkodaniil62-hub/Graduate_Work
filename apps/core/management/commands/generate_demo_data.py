# ============================================
# Кастомная команда управления для генерации демо-данных
# ============================================
# Custom management command for generating demo data
# ============================================
from datetime import date, time, timedelta
from typing import Any

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.bookings.models import Booking, BookingStatus, Table, TableZone
from apps.users.models import CustomUser

# ============================================
# Константы для демо-данных
# ============================================
# Constants for demo data
# ============================================
DEMO_EMAIL_DOMAIN = "@demo.teremok.local"
DEMO_PASSWORD = "DemoPassword123!"


# ============================================
# Основная команда
# ============================================
# Main command
# ============================================
class Command(BaseCommand):
    """
    Кастомная команда для генерации демо-данных ресторана.
    Custom command for generating restaurant demo data.
    """

    # ============================================
    # Помощь команды / Command help
    # ============================================
    help = (
        "Генерирует демо-данные для ресторана: "
        "пользователей, столы и бронирования. "
        "Используйте --clean для удаления демо-данных. / "
        "Generates demo data for the restaurant: "
        "users, tables, and bookings. "
        "Use --clean to remove demo data."
    )

    # ============================================
    # Добавление аргументов / Adding arguments
    # ============================================
    def add_arguments(self, parser) -> None:
        """
        Добавляет аргументы командной строки.
        Adds command-line arguments.
        """
        parser.add_argument(
            "--clean",
            action="store_true",
            help="Удалить все демо-данные / Remove all demo data",
        )
        parser.add_argument(
            "--users",
            type=int,
            default=5,
            help="Количество демо-пользователей (по умолчанию 5) / " "Number of demo users (default 5)",
        )
        parser.add_argument(
            "--tables",
            action="store_true",
            help="Создать демо-столы / Create demo tables",
        )
        parser.add_argument(
            "--bookings",
            action="store_true",
            help="Создать демо-бронирования / Create demo bookings",
        )
        parser.add_argument(
            "--all",
            action="store_true",
            help="Создать все демо-данные / Create all demo data",
        )

    # ============================================
    # Основная логика команды / Main command logic
    # ============================================
    def handle(self, *args: Any, **options: Any) -> None:
        """
        Основная точка входа команды.
        Main entry point of the command.
        """
        # Если указан флаг --clean, удаляем демо-данные
        # If --clean flag is specified, remove demo data
        if options["clean"]:
            self._clean_demo_data()
            return

        # Определяем, что нужно создать
        # Determine what needs to be created
        create_all = options["all"]
        create_users = create_all or options["users"] > 0
        create_tables = create_all or options["tables"]
        create_bookings = create_all or options["bookings"]

        self.stdout.write(self.style.SUCCESS("🚀 Начинаем генерацию демо-данных... / Starting demo data generation..."))

        try:
            if create_users:
                self._create_demo_users(options["users"])

            if create_tables:
                self._create_demo_tables()

            if create_bookings:
                self._create_demo_bookings()

            self.stdout.write(
                self.style.SUCCESS("✅ Демо-данные успешно сгенерированы! / Demo data generated successfully!")
            )
        except Exception as e:
            raise CommandError(f"Ошибка при генерации демо-данных: {e} / Error generating demo data: {e}")

    # ============================================
    # Очистка демо-данных / Cleaning demo data
    # ============================================
    def _clean_demo_data(self) -> None:
        """
        Удаляет все демо-данные, помеченные специальным доменом.
        Removes all demo data marked with a special domain.
        """
        self.stdout.write(self.style.WARNING("🧹 Начинаем очистку демо-данных... / Starting demo data cleanup..."))

        with transaction.atomic():
            # Удаляем демо-пользователей и связанные объекты
            # Remove demo users and related objects
            demo_users = CustomUser.objects.filter(email__endswith=DEMO_EMAIL_DOMAIN)
            users_count = demo_users.count()

            # Удаляем бронирования демо-пользователей
            # Remove bookings of demo users
            demo_bookings = Booking.objects.filter(user__in=demo_users)
            bookings_count = demo_bookings.count()
            demo_bookings.delete()

            # Удаляем демо-столы
            # Remove demo tables
            demo_tables = Table.objects.filter(name__startswith="Демо-")
            tables_count = demo_tables.count()
            demo_tables.delete()

            # Удаляем демо-пользователей
            # Remove demo users
            demo_users.delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Очистка завершена! Удалено:\n"
                f"   - Пользователей: {users_count}\n"
                f"   - Столов: {tables_count}\n"
                f"   - Бронирований: {bookings_count}\n"
                f"✅ Cleanup completed! Removed:\n"
                f"   - Users: {users_count}\n"
                f"   - Tables: {tables_count}\n"
                f"   - Bookings: {bookings_count}"
            )
        )

    # ============================================
    # Создание демо-пользователей / Creating demo users
    # ============================================
    def _create_demo_users(self, count: int) -> None:
        """
        Создаёт указанное количество демо-пользователей.
        Creates the specified number of demo users.
        """
        self.stdout.write(f"👤 Создаём {count} демо-пользователей... / Creating {count} demo users...")

        demo_names = [
            ("Иван", "Иванов", "+7 (900) 111-11-11"),
            ("Пётр", "Петров", "+7 (900) 222-22-22"),
            ("Мария", "Сидорова", "+7 (900) 333-33-33"),
            ("Анна", "Кузнецова", "+7 (900) 444-44-44"),
            ("Сергей", "Смирнов", "+7 (900) 555-55-55"),
            ("Елена", "Попова", "+7 (900) 666-66-66"),
            ("Алексей", "Васильев", "+7 (900) 777-77-77"),
            ("Ольга", "Новикова", "+7 (900) 888-88-88"),
            ("Дмитрий", "Морозов", "+7 (900) 999-99-99"),
            ("Наталья", "Волкова", "+7 (900) 000-00-00"),
        ]

        created_count = 0
        for i in range(count):
            first_name, last_name, phone = demo_names[i % len(demo_names)]
            email = f"demo{i + 1}{DEMO_EMAIL_DOMAIN}"

            # Пропускаем, если пользователь уже существует
            # Skip if user already exists
            if CustomUser.objects.filter(email=email).exists():
                self.stdout.write(self.style.WARNING(f"   ⚠️ {email} уже существует / already exists"))
                continue

            CustomUser.objects.create_user(
                email=email,
                password=DEMO_PASSWORD,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
            )
            created_count += 1
            self.stdout.write(self.style.SUCCESS(f"   ✅ Создан {email} / Created {email}"))

        self.stdout.write(
            self.style.SUCCESS(f"👤 Создано {created_count} пользователей / {created_count} users created")
        )

    # ============================================
    # Создание демо-столов / Creating demo tables
    # ============================================
    def _create_demo_tables(self) -> None:
        """
        Создаёт набор демо-столов для всех зон ресторана.
        Creates a set of demo tables for all restaurant zones.
        """
        self.stdout.write("🍽️ Создаём демо-столы... / Creating demo tables...")

        # ============================================
        # Конфигурация столов по зонам (с явной типизацией для mypy)
        # ============================================
        # Table configuration by zones (with explicit typing for mypy)
        # ============================================
        tables_config: list[dict[str, Any]] = [
            # ============================================
            # Основной зал (8 столов) / Main hall (8 tables)
            # ============================================
            {
                "name": "Демо-Стол 1",
                "capacity": 4,
                "zone": TableZone.MAIN_HALL,
                "location": "У окна",
                "x": 20,
                "y": 25,
            },
            {
                "name": "Демо-Стол 2",
                "capacity": 2,
                "zone": TableZone.MAIN_HALL,
                "location": "В центре",
                "x": 50,
                "y": 20,
            },
            {
                "name": "Демо-Стол 3",
                "capacity": 4,
                "zone": TableZone.MAIN_HALL,
                "location": "У окна",
                "x": 80,
                "y": 25,
            },
            {"name": "Демо-Стол 4", "capacity": 4, "zone": TableZone.MAIN_HALL, "location": "Слева", "x": 20, "y": 55},
            {
                "name": "Демо-Стол 5",
                "capacity": 6,
                "zone": TableZone.MAIN_HALL,
                "location": "В центре",
                "x": 50,
                "y": 55,
            },
            {
                "name": "Демо-Стол 6",
                "capacity": 4,
                "zone": TableZone.MAIN_HALL,
                "location": "Справа",
                "x": 80,
                "y": 55,
            },
            {
                "name": "Демо-Стол 7",
                "capacity": 2,
                "zone": TableZone.MAIN_HALL,
                "location": "Низ слева",
                "x": 35,
                "y": 80,
            },
            {
                "name": "Демо-Стол 8",
                "capacity": 2,
                "zone": TableZone.MAIN_HALL,
                "location": "Низ справа",
                "x": 65,
                "y": 80,
            },
            # ============================================
            # VIP-комната (3 стола) / VIP room (3 tables)
            # ============================================
            {
                "name": "Демо-VIP-1",
                "capacity": 8,
                "zone": TableZone.VIP_ROOM,
                "location": "Приватная зона",
                "x": 30,
                "y": 35,
            },
            {
                "name": "Демо-VIP-2",
                "capacity": 6,
                "zone": TableZone.VIP_ROOM,
                "location": "Приватная зона",
                "x": 70,
                "y": 35,
            },
            {
                "name": "Демо-VIP-3",
                "capacity": 10,
                "zone": TableZone.VIP_ROOM,
                "location": "Большой стол",
                "x": 50,
                "y": 70,
            },
            # ============================================
            # Веранда (5 столов) / Terrace (5 tables)
            # ============================================
            {
                "name": "Демо-Терраса-1",
                "capacity": 4,
                "zone": TableZone.TERRACE,
                "location": "У входа",
                "x": 25,
                "y": 30,
            },
            {
                "name": "Демо-Терраса-2",
                "capacity": 2,
                "zone": TableZone.TERRACE,
                "location": "В центре",
                "x": 50,
                "y": 30,
            },
            {
                "name": "Демо-Терраса-3",
                "capacity": 4,
                "zone": TableZone.TERRACE,
                "location": "У забора",
                "x": 75,
                "y": 30,
            },
            {
                "name": "Демо-Терраса-4",
                "capacity": 2,
                "zone": TableZone.TERRACE,
                "location": "Низ слева",
                "x": 35,
                "y": 65,
            },
            {
                "name": "Демо-Терраса-5",
                "capacity": 4,
                "zone": TableZone.TERRACE,
                "location": "Низ справа",
                "x": 65,
                "y": 65,
            },
        ]

        created_count = 0
        for config in tables_config:
            # ============================================
            # Извлекаем значения с явным приведением типов для mypy
            # ============================================
            # Extract values with explicit type casting for mypy
            # ============================================
            table_name: str = str(config["name"])
            table_capacity: int = int(config["capacity"])
            table_zone: str = str(config["zone"])
            table_location: str = str(config["location"])
            table_x: int = int(config["x"])
            table_y: int = int(config["y"])

            # Пропускаем, если стол уже существует
            # Skip if table already exists
            if Table.objects.filter(name=table_name).exists():
                self.stdout.write(self.style.WARNING(f"   ⚠️ {table_name} уже существует / already exists"))
                continue

            # Создаём стол с типизированными значениями
            # Create table with typed values
            Table.objects.create(
                name=table_name,
                capacity=table_capacity,
                zone=table_zone,
                location=table_location,
                position_x=table_x,
                position_y=table_y,
                is_active=True,
            )
            created_count += 1
            self.stdout.write(self.style.SUCCESS(f"   ✅ Создан {table_name} / Created {table_name}"))

        self.stdout.write(self.style.SUCCESS(f"🍽️ Создано {created_count} столов / {created_count} tables created"))

    # ============================================
    # Создание демо-бронирований / Creating demo bookings
    # ============================================
    def _create_demo_bookings(self) -> None:
        """
        Создаёт демо-бронирования для демо-пользователей на демо-столы.
        Creates demo bookings for demo users on demo tables.
        """
        self.stdout.write("📅 Создаём демо-бронирования... / Creating demo bookings...")

        # Получаем демо-пользователей и столы
        # Get demo users and tables
        demo_users = list(CustomUser.objects.filter(email__endswith=DEMO_EMAIL_DOMAIN))
        demo_tables = list(Table.objects.filter(name__startswith="Демо-"))

        if not demo_users:
            self.stdout.write(
                self.style.WARNING(
                    "⚠️ Нет демо-пользователей. Сначала создайте их. / No demo users. Create them first."
                )
            )
            return

        if not demo_tables:
            self.stdout.write(
                self.style.WARNING("⚠️ Нет демо-столов. Сначала создайте их. / No demo tables. Create them first.")
            )
            return

        # Временные слоты для бронирований
        # Time slots for bookings
        time_slots = [
            (time(10, 0), time(12, 0)),
            (time(12, 0), time(14, 0)),
            (time(14, 0), time(16, 0)),
            (time(16, 0), time(18, 0)),
            (time(18, 0), time(20, 0)),
            (time(20, 0), time(22, 0)),
        ]

        created_count = 0
        today = date.today()

        # Создаём бронирования на ближайшие 7 дней
        # Create bookings for the next 7 days
        for day_offset in range(7):
            booking_date = today + timedelta(days=day_offset)

            for table in demo_tables[:3]:  # Только первые 3 стола
                # Берём 2 слота на каждый стол в день
                # Take 2 slots per table per day
                for slot_index in range(2):
                    start_time, end_time = time_slots[slot_index * 2]

                    # Выбираем пользователя по кругу
                    # Select user in a round-robin fashion
                    user = demo_users[created_count % len(demo_users)]

                    # Проверяем, нет ли уже такого бронирования
                    # Check if such booking already exists
                    if Booking.objects.filter(
                        user=user,
                        table=table,
                        date=booking_date,
                        start_time=start_time,
                    ).exists():
                        continue

                    Booking.objects.create(
                        user=user,
                        table=table,
                        date=booking_date,
                        start_time=start_time,
                        end_time=end_time,
                        guests_count=min(table.capacity, 4),
                        status=BookingStatus.CONFIRMED,
                    )
                    created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"📅 Создано {created_count} бронирований / {created_count} bookings created")
        )
