"""
Import real cocoon prices from a CSV file (or a table pasted into a text file).

Used by:  python manage.py import_prices prices.csv
"""
import csv
import io
import re
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone

from .models import CocoonPrice, Market

# Column names we understand (after lower-casing and replacing spaces with "_")
COLUMN_ALIASES = {
    'market':       ('market', 'market_name', 'name'),
    'date':         ('date',),
    'cocoon_type':  ('cocoon_type', 'type', 'variety', 'cocoon'),
    'avg':          ('avg', 'average', 'avg_price', 'price', 'price_per_kg', 'modal'),
    'min':          ('min', 'min_price', 'minimum'),
    'max':          ('max', 'max_price', 'maximum'),
    'quantity':     ('quantity', 'quantity_kg', 'qty', 'qty_kg', 'kg'),
    'lots':         ('lots',),
    'district':     ('district',),
    'notes':        ('notes', 'source'),
}
REQUIRED = ('market', 'date', 'cocoon_type', 'avg')

TYPE_ALIASES = {
    'cb': 'crossbreed', 'crossbreed': 'crossbreed', 'cross-breed': 'crossbreed', 'cross breed': 'crossbreed',
    'bv': 'bivoltine',  'bivoltine': 'bivoltine',   'bi-voltine': 'bivoltine',   'bi voltine': 'bivoltine',
    'mv': 'multivoltine', 'multivoltine': 'multivoltine', 'multi-voltine': 'multivoltine', 'multi voltine': 'multivoltine',
}

DATE_FORMATS = ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y', '%d/%m/%y', '%d %B %Y', '%d %b %Y')


class ImportFileError(Exception):
    """The file itself cannot be used (missing columns, empty, ...)."""


@dataclass
class ImportResult:
    created: int = 0
    updated: int = 0
    deleted: int = 0
    markets_created: list = field(default_factory=list)
    skipped: list = field(default_factory=list)      # [(line_number, message), ...]


# ── small helpers ────────────────────────────────────────────
def _normalise_header(text):
    return re.sub(r'[\s\-]+', '_', (text or '').strip().lower())


def _number(text):
    """'₹1,234.50' -> Decimal('1234.50');  '' -> None"""
    cleaned = (text or '').strip()
    for junk in ('₹', 'Rs.', 'Rs', 'rs', ',', 'kg', 'Kg', 'KG'):
        cleaned = cleaned.replace(junk, '')
    cleaned = cleaned.strip()
    if cleaned == '':
        return None
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        raise ValueError(f'"{text}" is not a number')


def _date(text):
    text = (text or '').strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f'"{text}" is not a date (use YYYY-MM-DD or DD/MM/YYYY)')


def _find_market(name, district, cache, result):
    key = name.strip().lower()
    if key in cache:
        return cache[key]

    base = re.sub(r'\s+market$', '', name.strip(), flags=re.IGNORECASE)
    market = (
        Market.objects.filter(name__iexact=name.strip()).first()
        or Market.objects.filter(name__iexact=f'{base} Market').first()
        or Market.objects.filter(location__iexact=base).first()
    )
    if market is None:
        market = Market.objects.create(
            name=f'{base} Market', location=base, district=district or '',
        )
        result.markets_created.append(market.name)

    cache[key] = market
    return market


def _read_table(text):
    """Return (rows, header_map). Works with comma, semicolon or tab separated text."""
    text = text.lstrip('\ufeff')
    first_line = text.splitlines()[0] if text.strip() else ''
    if not first_line:
        raise ImportFileError('The file is empty.')

    delimiter = max((',', '\t', ';'), key=first_line.count)
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    header = [_normalise_header(h) for h in next(reader)]

    columns = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in header:
                columns[canonical] = header.index(alias)
                break

    missing = [c for c in REQUIRED if c not in columns]
    if missing:
        raise ImportFileError(
            'Missing column(s): ' + ', '.join(missing) +
            '. Found: ' + ', '.join(h for h in header if h) +
            '. Required: market, date, cocoon_type, avg (min, max, quantity_kg, lots, district, notes are optional).'
        )
    return reader, columns


# ── the import ───────────────────────────────────────────────
def import_prices(text, source='', dry_run=False, clear_existing=False):
    """
    Import price rows from CSV text. Bad rows are skipped and reported; good rows
    are still imported. Running the same file twice is safe (rows are updated,
    not duplicated). With dry_run=True nothing is saved.
    """
    reader, columns = _read_table(text)
    result = ImportResult()
    today = timezone.localdate()
    market_cache = {}

    def cell(row, name):
        index = columns.get(name)
        return row[index].strip() if index is not None and index < len(row) else ''

    with transaction.atomic():
        if clear_existing:
            result.deleted = CocoonPrice.objects.count()
            CocoonPrice.objects.all().delete()

        for row in reader:
            line = reader.line_num
            if not any(c.strip() for c in row):
                continue                                    # blank line
            try:
                market_name = cell(row, 'market')
                if not market_name:
                    raise ValueError('market is empty')

                type_text = cell(row, 'cocoon_type').lower()
                cocoon_type = TYPE_ALIASES.get(type_text)
                if cocoon_type is None:
                    raise ValueError(f'unknown cocoon type "{cell(row, "cocoon_type")}" (use CB, BV or MV)')

                price_date = _date(cell(row, 'date'))
                if price_date > today:
                    raise ValueError(f'date {price_date} is in the future')

                avg = _number(cell(row, 'avg'))
                low = _number(cell(row, 'min'))
                high = _number(cell(row, 'max'))
                if avg is None or avg <= 0:
                    raise ValueError('avg price is missing or not greater than 0')
                if low is not None and low > avg:
                    raise ValueError(f'min ({low}) is higher than avg ({avg})')
                if high is not None and high < avg:
                    raise ValueError(f'max ({high}) is lower than avg ({avg})')
                if low is not None and high is not None and low > high:
                    raise ValueError(f'min ({low}) is higher than max ({high})')
                if max(avg, low or 0, high or 0) > Decimal('99999.99'):
                    raise ValueError('price is too large')

                quantity = _number(cell(row, 'quantity'))
                quantity = int(round(quantity)) if quantity is not None else None
                lots = cell(row, 'lots')

                notes = '; '.join(p for p in (source, f'{lots} lots' if lots else '', cell(row, 'notes')) if p)

                market = _find_market(market_name, cell(row, 'district'), market_cache, result)
                _, created = CocoonPrice.objects.update_or_create(
                    market=market, cocoon_type=cocoon_type, date=price_date,
                    defaults={
                        'price_per_kg': avg,
                        'min_price':    low,
                        'max_price':    high,
                        'quantity_kg':  quantity,
                        'notes':        notes,
                    },
                )
                if created:
                    result.created += 1
                else:
                    result.updated += 1

            except ValueError as error:
                result.skipped.append((line, str(error)))

        if dry_run:
            transaction.set_rollback(True)

    return result