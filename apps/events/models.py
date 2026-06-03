from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel

User = get_user_model()


class Event(TimeStampedModel):
    class EventType(models.TextChoices):
        CONFERENCE  = 'conference',  'Conference'
        WEBINAR     = 'webinar',     'Webinar'
        TRAINING    = 'training',    'Training'
        WORKSHOP    = 'workshop',    'Workshop'
        OTHER       = 'other',       'Other'

    title        = models.JSONField()         # {"en": "...", "ru": "..."}
    description  = models.JSONField(default=dict)
    event_type   = models.CharField(max_length=20, choices=EventType.choices, default=EventType.WEBINAR)
    event_date   = models.DateTimeField()
    end_date     = models.DateTimeField(null=True, blank=True)

    # Joyi
    is_online    = models.BooleanField(default=True)
    online_link  = models.URLField(blank=True)
    location     = models.JSONField(default=dict)  # {"en": "Tashkent, Uzbekistan", "ru": "..."}

    max_participants = models.PositiveIntegerField(null=True, blank=True)
    is_published     = models.BooleanField(default=False)
    created_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = 'events'
        ordering = ['event_date']

    def __str__(self):
        title = self.title
        return title.get('en', '') if isinstance(title, dict) else str(title)

    @property
    def registered_count(self):
        return self.registrations.count()

    @property
    def is_full(self):
        if self.max_participants is None:
            return False
        return self.registered_count >= self.max_participants


class EventRegistration(TimeStampedModel):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    user  = models.ForeignKey(User, on_delete=models.CASCADE, related_name='event_registrations')
    note  = models.TextField(blank=True)

    class Meta:
        db_table = 'event_registrations'
        unique_together = ['event', 'user']   # Bir kishi bir tadbirga bir marta

    def __str__(self):
        return f"{self.user.full_name} → {self.event}"
