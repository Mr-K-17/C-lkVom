from rest_framework import serializers
from .models import RearingSchedule

class RearingScheduleSerializer(serializers.ModelSerializer):
    farmer_name = serializers.CharField(
        source='farmer.username', read_only=True
    )
    days_running = serializers.SerializerMethodField()

    class Meta:
        model = RearingSchedule
        fields = (
            'id',
            'farmer',
            'farmer_name',
            'batch_name',
            'current_stage',
            'cocoon_type',
            'start_date',
            'expected_harvest_date',
            'notes',
            'days_running',
            'created_at'
        )
        read_only_fields = ('id', 'farmer', 'created_at')

    def get_days_running(self, obj):
        from django.utils import timezone
        today = timezone.now().date()
        return (today - obj.start_date).days