from django.urls import path
from .views import DiseaseDetectionView, DiseaseHistoryView

urlpatterns = [
    path('detect/', DiseaseDetectionView.as_view(), name='detect'),
    path('history/', DiseaseHistoryView.as_view(), name='history'),
]