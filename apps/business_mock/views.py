from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from security.authentication import CustomJWTAuthentication
from security.permissions import IsAuthorizedForResource


class MockReportView(APIView):
    permission_classes = [IsAuthorizedForResource]

    # Эти параметры подхватит наш Permission Class
    required_resource = 'Report'
    required_action = 'READ'

    def get(self, request):
        return Response({"data": "Это секретный отчет, доступный только с ролью Manager"})

class ReportListView(APIView):
    """Эндпоинт доступен тем, у кого есть право READ на ресурс Report"""
    authentication_classes = [CustomJWTAuthentication]
    # IsAuthenticated нужен, чтобы DRF сразу выкидывал 401, если токена нет
    permission_classes = [IsAuthenticated, IsAuthorizedForResource]

    required_resource = 'Report'
    required_action = 'READ'

    def get(self, request):
        return Response({
            "status": "success",
            "data": [
                {"id": 1, "title": "Квартальный отчет за Q1", "owner": "Finance"},
                {"id": 2, "title": "Анализ рисков 2026", "owner": "Risk Dept"}
            ]
        })

class UserManagementView(APIView):
    """Эндпоинт доступен только тем, у кого есть право WRITE на ресурс User (Админы)"""
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated, IsAuthorizedForResource]

    required_resource = 'User'
    required_action = 'WRITE'

    def post(self, request):
        return Response({"message": "Пользователь успешно создан (имитация)"})