from django.urls import path
from .views import ReportListView, UserManagementView  # Убедись, что ты создал этот View

urlpatterns = [
    path('report/', ReportListView.as_view(), name='mock-reports'),
    path('users/create/', UserManagementView.as_view(), name='mock-user-create'),
]