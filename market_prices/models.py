from django.db import models
from django.conf import settings

class Market(models.Model):
    name         = models.CharField(max_length=100)
    location     = models.CharField(max_length=100)
    district     = models.CharField(max_length=100)
    state        = models.CharField(max_length=100, default='Karnataka')
    is_active    = models.BooleanField(default=True)
    latitude     = models.FloatField(null=True, blank=True)
    longitude    = models.FloatField(null=True, blank=True)
    geocoded_at  = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} — {self.district}"


class CocoonPrice(models.Model):
    COCOON_TYPES = [
        ('bivoltine', 'Bivoltine'),
        ('crossbreed', 'Crossbreed'),
        ('multivoltine', 'Multivoltine'),
    ]

    market       = models.ForeignKey(
        Market, on_delete=models.CASCADE,
        related_name='prices'
    )
    cocoon_type  = models.CharField(
        max_length=20,
        choices=COCOON_TYPES,
        default='crossbreed'
    )
    price_per_kg = models.DecimalField(
        max_digits=8, decimal_places=2
    )
    date         = models.DateField()
    min_price    = models.DecimalField(
        max_digits=8, decimal_places=2,
        null=True, blank=True
    )
    max_price    = models.DecimalField(
        max_digits=8, decimal_places=2,
        null=True, blank=True
    )
    quantity_kg  = models.IntegerField(
        null=True, blank=True,
        help_text='Total quantity traded in kg'
    )
    notes        = models.TextField(blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering             = ['-date', '-price_per_kg']
        unique_together      = ['market', 'cocoon_type', 'date']

    def __str__(self):
        return f"{self.market.name} — {self.cocoon_type} — ₹{self.price_per_kg}/kg — {self.date}"


class PriceAlert(models.Model):
    farmer       = models.ForeignKey(
        'accounts.FarmerProfile',
        on_delete=models.CASCADE,
        related_name='price_alerts'
    )
    target_price = models.DecimalField(
        max_digits=8, decimal_places=2
    )
    cocoon_type  = models.CharField(
        max_length=20,
        choices=CocoonPrice.COCOON_TYPES,
        default='crossbreed'
    )
    is_active    = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    

    def __str__(self):
        return f"{self.farmer.username} — Alert ₹{self.target_price}/kg"
    
class FarmerLocation(models.Model):
    """
    A farmer's home village (geocoded to coordinates) plus the travel-cost
    assumptions used to work out which market is actually worth the trip.
    """
    farmer = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='market_location'
    )
    village = models.CharField(max_length=150)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    geocoded_at = models.DateTimeField(null=True, blank=True)

    # ₹ per km for the round trip (fuel + time); a farmer can adjust this
    cost_per_km = models.DecimalField(max_digits=6, decimal_places=2, default=6.00)
    # Assumed kg carried per trip, used to spread the travel cost per kg of cocoon
    typical_load_kg = models.PositiveIntegerField(default=50)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.farmer.username} — {self.village}"