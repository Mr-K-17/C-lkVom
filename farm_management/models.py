from django.db import models
from django.conf import settings

class RearingSchedule(models.Model):
    STAGE_CHOICES = [
        ('egg', 'Egg Stage'),
        ('instar1', '1st Instar'),
        ('instar2', '2nd Instar'),
        ('instar3', '3rd Instar'),
        ('instar4', '4th Instar'),
        ('instar5', '5th Instar'),
        ('spinning', 'Spinning / Cocoon'),
        ('harvested', 'Harvested'),
    ]
    
    COCOON_TYPE_CHOICES = [
        ('bivoltine', 'Bivoltine'),
        ('crossbreed', 'Crossbreed'),
        ('multivoltine', 'Multivoltine'),
    ]

    farmer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    batch_name = models.CharField(max_length=100)
    current_stage = models.CharField(
        max_length=20, choices=STAGE_CHOICES, default='egg'
    )
    
    cocoon_type = models.CharField(
        max_length=20, choices=COCOON_TYPE_CHOICES, default='crossbreed',
        help_text='Used to match this batch against market prices for harvest timing advice.'
    )
    start_date = models.DateField()
    expected_harvest_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.farmer.username} — {self.batch_name} [{self.current_stage}]"