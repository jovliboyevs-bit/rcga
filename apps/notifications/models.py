from django.db import models
from apps.core.models import TimeStampedModel


class Notification(TimeStampedModel):
    """
    Foydalanuvchi uchun in-app bildirishnomalar.
    (Bell icon — frontend da ko'rinadi)
    """

    class NotificationType(models.TextChoices):
        PUBLICATION_APPROVED = 'pub_approved',  'Publication Approved'
        PUBLICATION_REJECTED = 'pub_rejected',  'Publication Rejected'
        PUBLICATION_PENDING  = 'pub_pending',   'New Publication (Admin)'
        EVENT_REMINDER       = 'event_reminder','Event Reminder'
        SYSTEM               = 'system',        'System Message'

    user       = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    title      = models.CharField(max_length=200)
    message    = models.TextField()
    notif_type = models.CharField(max_length=30, choices=NotificationType.choices)

    # Qaysi ob'ektga bog'liq (ixtiyoriy)
    object_id  = models.UUIDField(null=True, blank=True)   # Publication yoki Event ID si

    is_read    = models.BooleanField(default=False)
    read_at    = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} — {self.title}"

    def mark_as_read(self):
        from django.utils import timezone
        self.is_read = True
        self.read_at = timezone.now()
        self.save(update_fields=['is_read', 'read_at'])
