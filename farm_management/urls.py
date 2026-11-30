from django.urls import path
from .views import (
    RearingScheduleListCreateView,
    RearingScheduleDetailView,
    UpdateStageView,
    FarmDashboardView
)

urlpatterns = [
    path('dashboard/', FarmDashboardView.as_view(), name='dashboard'),
    path('schedules/', RearingScheduleListCreateView.as_view(), name='schedules'),
    path('schedules/<int:pk>/', RearingScheduleDetailView.as_view(), name='schedule-detail'),
    path('schedules/<int:pk>/update-stage/', UpdateStageView.as_view(), name='update-stage'),
]