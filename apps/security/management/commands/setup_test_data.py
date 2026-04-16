from django.core.management.base import BaseCommand
from security.models import User, Role, Resource, Action, Permission


class Command(BaseCommand):
    help = "Заполняет БД начальными данными для демонстрации"

    def handle(self, *args, **kwargs):
        self.stdout.write("Начало инициализации данных...")

        # 1. Создаем Действия
        read_act, _ = Action.objects.get_or_create(name="READ")
        write_act, _ = Action.objects.get_or_create(name="WRITE")

        # 2. Создаем Ресурсы
        report_res, _ = Resource.objects.get_or_create(name="Report")
        doc_res, _ = Resource.objects.get_or_create(name="Document")

        # 3. Создаем Роли
        manager_role, _ = Role.objects.get_or_create(name="Manager")
        employee_role, _ = Role.objects.get_or_create(name="Employee")

        # 4. Назначаем права ролям
        # Менеджер может читать отчеты
        Permission.objects.get_or_create(role=manager_role, resource=report_res, action=read_act)
        # Сотрудник может читать документы
        Permission.objects.get_or_create(role=employee_role, resource=doc_res, action=read_act)

        # 5. Создаем тестовых пользователей
        admin_email = "admin@test.com"
        if not User.objects.filter(email=admin_email).exists():
            admin = User.objects.create_superuser(
                email=admin_email,
                password="password123",
                first_name="Admin",
                last_name="System"
            )
            self.stdout.write(self.style.SUCCESS(f"Создан суперпользователь: {admin_email}"))
        else:
            self.stdout.write(f"Пользователь {admin_email} уже существует")

        # 1. Используем get_or_create для пользователя
        user_test, created = User.objects.get_or_create(
            email="manager@test.com",
            defaults={
                "first_name": "Ivan",
                "last_name": "Ivanov",
                "is_active": True
            }
        )

        if created:
            user_test.set_password("password123")
            user_test.save()
            self.stdout.write(self.style.SUCCESS("Создан пользователь manager@test.com"))
        else:
            self.stdout.write("Менеджер уже существует")

        # 2. Так же поступаем с ролями и разрешениями
        manager_role, _ = Role.objects.get_or_create(name="Manager")

        # Добавляем роль пользователю (add() внутри Django не создает дублей, так что это безопасно)
        user_test.roles.add(manager_role)

        self.stdout.write(self.style.SUCCESS("Данные успешно загружены!"))