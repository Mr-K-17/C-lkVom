from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import FarmerProfile

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=True, validators=[validate_password]
    )
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = FarmerProfile
        fields = (
            'username', 'password', 'password2',
            'email', 'first_name', 'last_name',
            'phone_number', 'village', 'district',
            'state', 'farm_area_acres'
        )

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError(
                {"password": "Passwords do not match!"}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = FarmerProfile.objects.create_user(**validated_data)
        return user


class FarmerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FarmerProfile
        fields = (
            'id', 'username', 'email',
            'first_name', 'last_name',
            'phone_number', 'village',
            'district', 'state',
            'farm_area_acres', 'created_at'
        )
        read_only_fields = ('id', 'username', 'created_at')