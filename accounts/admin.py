from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import FarmerProfile

@admin.register(FarmerProfile)
class FarmerProfileAdmin(UserAdmin):
    list_display = ('username', 'email', 'village', 'district', 'state', 'phone_number')
    fieldsets = UserAdmin.fieldsets + (
        ('Farm Details', {'fields': ('phone_number', 'village', 'district', 'state', 'farm_area_acres')}),
    )