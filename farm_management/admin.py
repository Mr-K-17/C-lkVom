from django.contrib import admin
from .models import RearingSchedule

@admin.register(RearingSchedule)
class RearingScheduleAdmin(admin.ModelAdmin):
    list_display = ('farmer', 'batch_name', 'current_stage', 'start_date', 'expected_harvest_date')
    list_filter = ('current_stage',)