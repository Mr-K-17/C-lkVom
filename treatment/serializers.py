from rest_framework import serializers
from .models import TreatmentGuide

class TreatmentGuideSerializer(serializers.ModelSerializer):
    class Meta:
        model = TreatmentGuide
        fields = (
            'id',
            'disease_name',
            'cause',
            'symptoms',
            'treatment',
            'prevention',
            'severity'
        )