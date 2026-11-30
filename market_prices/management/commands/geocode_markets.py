import time

from django.core.management.base import BaseCommand
from django.utils import timezone

from market_prices.geocode import geocode_place
from market_prices.models import Market


class Command(BaseCommand):
    help = 'Look up map coordinates for any Market that does not have them yet (needed for the travel-cost feature).'

    def add_arguments(self, parser):
        parser.add_argument('--all', action='store_true', help='Re-geocode every market, even ones that already have coordinates')

    def handle(self, *args, **options):
        markets = Market.objects.all() if options['all'] else Market.objects.filter(latitude__isnull=True)
        if not markets:
            self.stdout.write('Nothing to do - every market already has coordinates.')
            return

        found = 0
        for i, market in enumerate(markets):
            if i > 0:
                time.sleep(1)  # be polite to the free lookup service
            place = f'{market.location}, {market.district}, {market.state}, India'
            result = geocode_place(place)
            if result is None:
                self.stdout.write(self.style.WARNING(f'  Could not find coordinates for "{market.name}" ({place})'))
                continue
            market.latitude, market.longitude = result
            market.geocoded_at = timezone.now()
            market.save(update_fields=['latitude', 'longitude', 'geocoded_at'])
            found += 1
            self.stdout.write(f'  {market.name}: {market.latitude:.4f}, {market.longitude:.4f}')

        self.stdout.write(self.style.SUCCESS(f'Geocoded {found} of {markets.count()} markets.'))