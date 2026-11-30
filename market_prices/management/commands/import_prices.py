from django.core.management.base import BaseCommand, CommandError

from market_prices.importer import ImportFileError, import_prices
from market_prices.models import CocoonPrice


class Command(BaseCommand):
    help = (
        'Import cocoon prices from a CSV file.\n'
        'Columns: market, date, cocoon_type, avg  (optional: min, max, quantity_kg, lots, district, notes)'
    )

    def add_arguments(self, parser):
        parser.add_argument('file', help='Path to the CSV file')
        parser.add_argument('--source', default='', help='Where the prices came from, saved in each row\'s notes')
        parser.add_argument('--dry-run', action='store_true', help='Check the file and show the result without saving')
        parser.add_argument('--clear-existing', action='store_true',
                            help='Delete ALL existing price rows first (use this once to remove the demo data)')
        parser.add_argument('--yes', action='store_true', help='Do not ask for confirmation with --clear-existing')

    def handle(self, *args, **options):
        try:
            with open(options['file'], encoding='utf-8-sig') as f:
                text = f.read()
        except FileNotFoundError:
            raise CommandError(f"File not found: {options['file']}")
        except UnicodeDecodeError:
            raise CommandError('The file is not UTF-8. In Excel use "Save As > CSV UTF-8".')

        dry_run = options['dry_run']

        if options['clear_existing'] and not options['yes'] and not dry_run:
            count = CocoonPrice.objects.count()
            answer = input(f'This will delete all {count} existing price rows before importing. Type yes to continue: ')
            if answer.strip().lower() != 'yes':
                raise CommandError('Cancelled. Nothing was changed.')

        try:
            result = import_prices(
                text, source=options['source'], dry_run=dry_run, clear_existing=options['clear_existing'],
            )
        except ImportFileError as error:
            raise CommandError(str(error))

        prefix = '[DRY RUN - nothing saved] ' if dry_run else ''
        if result.deleted:
            self.stdout.write(f'{prefix}Deleted old rows: {result.deleted}')
        for name in result.markets_created:
            self.stdout.write(f'{prefix}New market created: {name}')
        self.stdout.write(self.style.SUCCESS(
            f'{prefix}Prices added: {result.created}, updated: {result.updated}, skipped: {len(result.skipped)}'
        ))
        for line, message in result.skipped:
            self.stdout.write(self.style.WARNING(f'  line {line}: {message}'))