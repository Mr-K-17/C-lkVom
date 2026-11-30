from django.core.management.base import BaseCommand

from market_prices.seed import seed_market_data


class Command(BaseCommand):
    help = 'Create the Karnataka cocoon markets and DEMO prices (random sample data, not real rates).'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=7, help='How many days of sample prices to create.')

    def handle(self, *args, **options):
        result = seed_market_data(days=max(1, options['days']))
        self.stdout.write(self.style.SUCCESS(
            f"Markets created: {result['markets_created']}, "
            f"prices created: {result['prices_created']}, "
            f"total markets: {result['total_markets']}"
        ))
        self.stdout.write(self.style.WARNING('These prices are random demo values, not real market rates.'))