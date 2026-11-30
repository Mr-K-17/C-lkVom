from django.contrib import admin
from .models import TreatmentGuide

@admin.register(TreatmentGuide)
class TreatmentGuideAdmin(admin.ModelAdmin):
    list_display = ('disease_name', 'severity')
    list_filter = ('severity',)