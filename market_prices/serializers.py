from rest_framework import serializers

from .models import CocoonPrice, Market, PriceAlert


class MarketSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Market
        fields = ('id', 'name', 'location', 'district', 'state', 'is_active')


class CocoonPriceSerializer(serializers.ModelSerializer):
    market_name     = serializers.CharField(source='market.name', read_only=True)
    market_location = serializers.CharField(source='market.location', read_only=True)
    district        = serializers.CharField(source='market.district', read_only=True)
    price_trend     = serializers.SerializerMethodField()

    class Meta:
        model  = CocoonPrice
        fields = (
            'id', 'market', 'market_name', 'market_location',
            'district', 'cocoon_type', 'price_per_kg',
            'min_price', 'max_price', 'quantity_kg',
            'date', 'notes', 'price_trend', 'created_at',
        )

    def get_price_trend(self, obj):
        """
        Change compared with the previous recorded price for the same market
        and cocoon type. The views annotate `prev_price` so this needs no extra
        query per row; the fallback below only runs if it was not annotated.
        """
        if hasattr(obj, 'prev_price'):
            previous = obj.prev_price
        else:
            previous = (
                CocoonPrice.objects
                .filter(market=obj.market, cocoon_type=obj.cocoon_type, date__lt=obj.date)
                .order_by('-date')
                .values_list('price_per_kg', flat=True)
                .first()
            )

        if previous is None:
            return {'direction': 'new', 'change': 0}

        diff = float(obj.price_per_kg) - float(previous)
        if diff > 0:
            return {'direction': 'up', 'change': round(diff, 2)}
        if diff < 0:
            return {'direction': 'down', 'change': round(abs(diff), 2)}
        return {'direction': 'stable', 'change': 0}


class PriceAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model            = PriceAlert
        fields           = ('id', 'farmer', 'target_price', 'cocoon_type', 'is_active', 'created_at')
        read_only_fields = ('farmer', 'is_active')

    def validate_target_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('Target price must be greater than 0.')
        return value