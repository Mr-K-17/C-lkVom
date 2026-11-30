from django.contrib import admin
from .models import Market, CocoonPrice, PriceAlert

@admin.register(Market)
class MarketAdmin(admin.ModelAdmin):
    list_display  = ('name', 'location', 'district', 'is_active')
    list_filter   = ('is_active', 'district')
    search_fields = ('name', 'location', 'district')

@admin.register(CocoonPrice)
class CocoonPriceAdmin(admin.ModelAdmin):
    list_display  = ('market', 'cocoon_type', 'price_per_kg', 'date', 'quantity_kg')
    list_filter   = ('cocoon_type', 'date', 'market')
    search_fields = ('market__name',)
    ordering      = ('-date', '-price_per_kg')

@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    list_display = ('farmer', 'target_price', 'cocoon_type', 'is_active')