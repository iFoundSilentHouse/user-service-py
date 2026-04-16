from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from .models import User, Role, Permission, Resource, Action


class SecurityTests(APITestCase):
    def setUp(self):
        # Создаем ресурсы и права
        self.resource = Resource.objects.create(name='Report')
        self.action = Action.objects.create(name='READ')
        self.role_manager = Role.objects.create(name='Manager')
        Permission.objects.create(role=self.role_manager, resource=self.resource, action=self.action)

        # Создаем пользователей
        self.manager = User.objects.create_user(email='manager@test.com', password='password123')
        self.manager.roles.add(self.role_manager)

        self.hacker = User.objects.create_user(email='hacker@test.com', password='password123')
        # У хакера нет ролей

    def test_manager_can_read_report(self):
        """Менеджер должен получить доступ"""
        self.client.force_authenticate(user=self.manager)
        response = self.client.get('/api/business/report/')
        self.assertEqual(response.status_code, 200)

    def test_unauthorized_user_is_forbidden(self):
        """Пользователь без роли должен получить 403"""
        self.client.force_authenticate(user=self.hacker)
        response = self.client.get('/api/business/report/')
        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_request_is_unauthorized(self):
        """Запрос без токена должен получить 403"""
        self.client.logout()
        response = self.client.get('/api/business/report/')
        self.assertEqual(response.status_code, 403)