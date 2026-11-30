from rest_framework import serializers
from .models import DiseaseReport

class DiseaseReportSerializer(serializers.ModelSerializer):
    farmer_name = serializers.CharField(
        source='farmer.username', read_only=True
    )

    class Meta:
        model = DiseaseReport
        fields = (
            'id',
            'farmer',
            'farmer_name',
            'image',
            'predicted_disease',
            'confidence_score',
            'treatment_suggestion',
            'created_at'
        )
        read_only_fields = (
            'id',
            'farmer',
            'predicted_disease',
            'confidence_score',
            'treatment_suggestion',
            'created_at'
        )