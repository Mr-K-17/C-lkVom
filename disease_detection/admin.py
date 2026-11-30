from django.contrib import admin
from .models import DiseaseReport

@admin.register(DiseaseReport)
class DiseaseReportAdmin(admin.ModelAdmin):
    list_display = ('farmer', 'predicted_disease', 'confidence_score', 'created_at')
    list_filter = ('predicted_disease',)