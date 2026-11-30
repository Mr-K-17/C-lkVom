"""
Demo data for the market prices module.

IMPORTANT: the prices created here are RANDOM SAMPLE VALUES for testing the
screens. They are not real market rates. Enter real prices through the Django
admin (Cocoon prices) before showing the app to farmers or evaluators.
"""
import random
from datetime import timedelta

from django.utils import timezone

from .models import CocoonPrice, Market

MARKETS = [
    {'name': 'Ramanagara Market',  'location': 'Ramanagara',  'district': 'Ramanagara'},
    {'name': 'Sidlaghatta Market', 'location': 'Sidlaghatta', 'district': 'Chikkaballapura'},
    {'name': 'Mysuru Market',      'location': 'Mysuru',      'district': 'Mysuru'},
    {'name': 'Kollegal Market',    'location': 'Kollegal',    'district': 'Chamarajanagar'},
    {'name': 'Channapatna Market', 'location': 'Channapatna', 'district': 'Ramanagara'},
]

BASE_PRICE = 480
TYPE_ADJUSTMENT = {'bivoltine': 20, 'crossbreed': 0, 'multivoltine': -20}


def seed_market_data(days=7):
    """Create the markets (if missing) and sample prices for the last `days` days."""
    markets_created = 0
    for data in MARKETS:
        _, is_new = Market.objects.get_or_create(name=data['name'], defaults=data)
        markets_created += int(is_new)

    today = timezone.localdate()
    prices_created = 0

    for i in range(days):
        price_date = today - timedelta(days=i)
        for market in Market.objects.filter(is_active=True):
            for cocoon_type, adjustment in TYPE_ADJUSTMENT.items():
                price = BASE_PRICE + random.randint(-30, 30) + adjustment
                _, is_new = CocoonPrice.objects.get_or_create(
                    market=market,
                    cocoon_type=cocoon_type,
                    date=price_date,
                    defaults={
                        'price_per_kg': price,
                        'min_price':    price - 10,
                        'max_price':    price + 10,
                        'quantity_kg':  random.randint(500, 2000),
                        'notes':        'Demo data',
                    },
                )
                prices_created += int(is_new)

    return {
        'markets_created': markets_created,
        'prices_created':  prices_created,
        'total_markets':   Market.objects.count(),
    }