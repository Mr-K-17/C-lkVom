from django.urls import path
from .views import (
    TreatmentListView,
    TreatmentDetailView,
    TreatmentByDiseaseView,
    AddTreatmentDataView
)

urlpatterns = [
    path('', TreatmentListView.as_view(), name='treatment-list'),
    path('<int:pk>/', TreatmentDetailView.as_view(), name='treatment-detail'),
    path('disease/<str:disease_name>/', TreatmentByDiseaseView.as_view(), name='treatment-by-disease'),
    path('seed-data/', AddTreatmentDataView.as_view(), name='seed-data'),
]