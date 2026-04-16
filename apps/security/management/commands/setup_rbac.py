from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from security.models import Role, Resource, Action, Permission

User = get_user_model()

class Command(BaseCommand):
    help = 'Инициализация базовых ролей и доступов для разработки'

    def handle(self, *args, **options):
        self.stdout.write("Инициализация RBAC...")

        # 1. Создаем ресурсы
        report_res, _ = Resource.objects.get_or_create(name='Report')
        user_res, _ = Resource.objects.get_or_create(name='User')

        # 2. Создаем действия
        read_act, _ = Action.objects.get_or_create(name='READ')
        write_act, _ = Action.objects.get_or_create(name='WRITE')

        # 3. Создаем роли
        admin_role, _ = Role.objects.get_or_create(name='Admin')
        manager_role, _ = Role.objects.get_or_create(name='Manager')

        # 4. Назначаем права
        # Менеджер может только ЧИТАТЬ отчеты
        Permission.objects.get_or_create(
            role=manager_role, resource=report_res, action=read_act
        )
        # Админ может ВСЁ (для примера добавим чтение пользователей)
        Permission.objects.get_or_create(
            role=admin_role, resource=user_res, action=write_act
        )

        # 5. Создаем тестовых пользователей
        manager_user, created = User.objects.get_or_create(
            email='manager@test.com',
            defaults={'is_staff': True}
        )
        if created:
            manager_user.set_password('password123')
            manager_user.save()
        manager_user.roles.add(manager_role)

        self.stdout.write(self.style.SUCCESS('Готово! Данные созданы.'))