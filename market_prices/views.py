from datetime import timedelta
from decimal import Decimal

from django.db.models import Avg, Max, Min, Q,OuterRef, Subquery
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from farm_management.models import RearingSchedule

from .models import CocoonPrice, Market, PriceAlert
from .seed import seed_market_data
from .serializers import CocoonPriceSerializer, MarketSerializer, PriceAlertSerializer

VALID_TYPES  = [value for value, _ in CocoonPrice.COCOON_TYPES]
DEFAULT_TYPE = 'crossbreed'


def get_cocoon_type(request):
    """Return the ?type= value, or None if it is not a known cocoon type."""
    value = request.query_params.get('type', DEFAULT_TYPE)
    return value if value in VALID_TYPES else None


def invalid_type_response():
    return Response(
        {'error': 'Invalid cocoon type.', 'valid_types': VALID_TYPES},
        status=status.HTTP_400_BAD_REQUEST,
    )


def with_previous_price(queryset):
    """Annotate each price with the previous recorded price for the same market and cocoon type."""
    previous = (
        CocoonPrice.objects
        .filter(
            market=OuterRef('market'),
            cocoon_type=OuterRef('cocoon_type'),
            date__lt=OuterRef('date'),
        )
        .order_by('-date')
        .values('price_per_kg')[:1]
    )
    return queryset.annotate(prev_price=Subquery(previous))

def latest_best_price(cocoon_type):
    """
    The best (highest) price on the most recent day available for this cocoon
    type, plus the 7-day average up to that day. Returns (None, None) if there
    is no price data at all for this type yet.
    """
    today = timezone.localdate()
    base = CocoonPrice.objects.filter(cocoon_type=cocoon_type, market__is_active=True, date__lte=today)
    latest_date = base.aggregate(latest=Max('date'))['latest']
    if latest_date is None:
        return None, None

    best = base.filter(date=latest_date).select_related('market').order_by('-price_per_kg').first()
    week_avg = base.filter(date__gte=latest_date - timedelta(days=7)).aggregate(avg=Avg('price_per_kg'))['avg']
    return best, week_avg

def get_recommendation(current, average):
    """
    Return a code instead of a sentence so the frontend can show it in
    English, Kannada or Hindi.  code is one of: sell, wait, stable, none.
    """
    if current is None or not average:
        return {'code': 'none', 'current_price': None, 'week_average': None}

    current = float(current)
    average = float(average)

    if current > average * 1.05:
        code = 'sell'
    elif current < average * 0.95:
        code = 'wait'
    else:
        code = 'stable'

    return {
        'code':          code,
        'current_price': round(current, 2),
        'week_average':  round(average, 2),
    }


class TodayPricesView(APIView):
    """GET /api/market/today/?type=crossbreed  - latest prices for one cocoon type."""
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        cocoon_type = get_cocoon_type(request)
        if cocoon_type is None:
            return invalid_type_response()

        today = timezone.localdate()
        base = CocoonPrice.objects.filter(
            cocoon_type=cocoon_type,
            market__is_active=True,
            date__lte=today,
        )

        # Use today's prices, or the most recent day that has any.
        price_date = base.aggregate(latest=Max('date'))['latest']
        if price_date is None:
            return Response({
                'message':        'No price data available yet.',
                'cocoon_type':    cocoon_type,
                'date':           str(today),
                'is_today':       False,
                'prices':         [],
                'best_market':    None,
                'week_average':   None,
                'recommendation': get_recommendation(None, None),
                'total_markets':  0,
            })

        prices = list(
            with_previous_price(base.filter(date=price_date).select_related('market'))
            .order_by('-price_per_kg')
        )
        best = prices[0]

        week_avg = base.filter(
            date__gte=price_date - timedelta(days=7)
        ).aggregate(avg=Avg('price_per_kg'))['avg']

        return Response({
            'cocoon_type': cocoon_type,
            'date':        str(price_date),
            'is_today':    price_date == today,
            'prices':      CocoonPriceSerializer(prices, many=True).data,
            'best_market': {
                'name':         best.market.name,
                'location':     best.market.location,
                'price_per_kg': str(best.price_per_kg),
            },
            'week_average':   round(float(week_avg), 2) if week_avg is not None else None,
            'recommendation': get_recommendation(best.price_per_kg, week_avg),
            'total_markets':  len(prices),
        })


class PriceHistoryView(APIView):
    """GET /api/market/history/?type=crossbreed&days=7&market_id=1"""
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        cocoon_type = get_cocoon_type(request)
        if cocoon_type is None:
            return invalid_type_response()

        try:
            days      = int(request.query_params.get('days', 7))
            market_id = request.query_params.get('market_id')
            market_id = int(market_id) if market_id else None
        except ValueError:
            return Response(
                {'error': 'days and market_id must be numbers.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        days       = max(1, min(days, 365))
        start_date = timezone.localdate() - timedelta(days=days)

        prices = CocoonPrice.objects.filter(
            date__gte=start_date,
            cocoon_type=cocoon_type,
            market__is_active=True,
        )
        if market_id:
            prices = prices.filter(market_id=market_id)

        history = list(
            with_previous_price(prices.select_related('market')).order_by('date', 'market__name')
        )

        # One point per day for the trend chart
        daily = (
            prices.values('date')
            .annotate(average=Avg('price_per_kg'), lowest=Min('price_per_kg'), highest=Max('price_per_kg'))
            .order_by('date')
        )
        daily_average = [
            {
                'date':    str(row['date']),
                'average': round(float(row['average']), 2),
                'lowest':  float(row['lowest']),
                'highest': float(row['highest']),
            }
            for row in daily
        ]

        chart_data = {}
        for p in history:
            chart_data.setdefault(str(p.date), []).append({
                'market': p.market.name,
                'price':  float(p.price_per_kg),
            })

        return Response({
            'history':       CocoonPriceSerializer(history, many=True).data,
            'chart_data':    chart_data,
            'daily_average': daily_average,
            'days':          days,
            'cocoon_type':   cocoon_type,
        })


class MarketListView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class   = MarketSerializer
    queryset           = Market.objects.filter(is_active=True)


class PriceAlertView(APIView):
    """
    GET  /api/market/alerts/  - the farmer's active alerts. Each one includes the best
                                current price and `triggered` (price reached the target).
    POST /api/market/alerts/  - create an alert {target_price, cocoon_type}
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        alerts = list(
            PriceAlert.objects.filter(farmer=request.user, is_active=True).order_by('-created_at')
        )
        # Best current price for each cocoon type that has an alert
        best_by_type = {}
        for cocoon_type in {a.cocoon_type for a in alerts}:
            best, _ = latest_best_price(cocoon_type)
            if best:
                best_by_type[cocoon_type] = best

        data = PriceAlertSerializer(alerts, many=True).data
        for alert, item in zip(alerts, data):
            best = best_by_type.get(alert.cocoon_type)
            item['current_price']  = str(best.price_per_kg) if best else None
            item['current_market'] = best.market.name if best else None
            item['triggered']      = bool(best and best.price_per_kg >= Decimal(alert.target_price))
        return Response(data)

    def post(self, request):
        serializer = PriceAlertSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(farmer=request.user)
            return Response({
                'message': 'Price alert set successfully!',
                'alert':   serializer.data,
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PriceAlertDetailView(APIView):
    """DELETE /api/market/alerts/<id>/  - remove one of the farmer's own alerts."""
    permission_classes = (IsAuthenticated,)

    def delete(self, request, pk):
        deleted, _ = PriceAlert.objects.filter(pk=pk, farmer=request.user).delete()
        if not deleted:
            return Response({'error': 'Alert not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SeedMarketDataView(APIView):
    """
    POST /api/market/seed-data/  - admin only. Creates DEMO markets and random sample prices.
    (The same thing is available as:  python manage.py seed_market_data)
    """
    permission_classes = (IsAdminUser,)

    def post(self, request):
        result = seed_market_data()
        return Response({'message': 'Demo market data seeded successfully!', **result})
    
class HarvestAdvisoryView(APIView):
    """
    GET /api/market/harvest-advisory/  - for the logged-in farmer, batches that are
    close to harvest, each paired with a sell/wait recommendation for its cocoon
    type. "Close to harvest" means the 5th instar or spinning stage, or an
    expected harvest date within the next ADVISORY_WINDOW_DAYS days.
    """
    permission_classes = (IsAuthenticated,)
    ADVISORY_WINDOW_DAYS = 7
    NEAR_HARVEST_STAGES = ('instar5', 'spinning')

    def get(self, request):
        today = timezone.localdate()
        window_end = today + timedelta(days=self.ADVISORY_WINDOW_DAYS)

        batches = (
            RearingSchedule.objects
            .filter(farmer=request.user)
            .exclude(current_stage='harvested')
            .filter(
                Q(current_stage__in=self.NEAR_HARVEST_STAGES) |
                Q(expected_harvest_date__gte=today, expected_harvest_date__lte=window_end)
            )
            .order_by('expected_harvest_date', 'batch_name')
        )

        results = []
        for batch in batches:
            best, week_avg = latest_best_price(batch.cocoon_type)
            days_left = (batch.expected_harvest_date - today).days if batch.expected_harvest_date else None
            results.append({
                'batch_id':               batch.id,
                'batch_name':             batch.batch_name,
                'current_stage':          batch.current_stage,
                'cocoon_type':            batch.cocoon_type,
                'expected_harvest_date':  str(batch.expected_harvest_date) if batch.expected_harvest_date else None,
                'days_until_harvest':     days_left,
                'best_market': {
                    'name':         best.market.name,
                    'price_per_kg': str(best.price_per_kg),
                } if best else None,
                'week_average':   round(float(week_avg), 2) if week_avg is not None else None,
                'recommendation': get_recommendation(best.price_per_kg if best else None, week_avg),
            })

        return Response(results)