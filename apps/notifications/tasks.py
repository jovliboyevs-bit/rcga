from config.celery import app
from django.core.mail import send_mail
from django.conf import settings


# ── Notification yaratish helper ─────────────────────────────────────────────

def create_notification(user, title, message, notif_type, object_id=None):
    """
    In-app notification yaratish.
    Bu funksiya to'g'ridan-to'g'ri chaqiriladi (Celery shart emas).
    """
    from .models import Notification
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notif_type=notif_type,
        object_id=object_id,
    )


# ── Celery Tasks (Email) ──────────────────────────────────────────────────────

@app.task(bind=True, max_retries=3)
def send_email_task(self, to_email, subject, message):
    """
    Asinxron email yuborish.
    Xato bo'lsa 3 marta qayta urinadi.
    """
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to_email],
            fail_silently=False,
        )
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@app.task
def notify_publication_approved(publication_id):
    """
    Publication tasdiqlanganda autharga email + in-app notification.
    Admin 'published' qilganda bu task chaqiriladi.
    """
    from apps.publications.models import Publication
    from apps.users.models import User

    try:
        pub   = Publication.objects.select_related('author').get(id=publication_id)
        user  = pub.author
        if not user:
            return

        title_en = pub.title.get('en', 'Your publication') if isinstance(pub.title, dict) else str(pub.title)

        # In-app notification
        create_notification(
            user=user,
            title="Publication Approved ✅",
            message=f"Your publication '{title_en}' has been approved and published.",
            notif_type='pub_approved',
            object_id=publication_id,
        )

        # Email
        send_email_task.delay(
            to_email=user.email,
            subject="[RCGA] Your publication has been approved",
            message=(
                f"Dear {user.full_name},\n\n"
                f"Great news! Your publication '{title_en}' has been approved "
                f"and is now available on the RCGA Digital Platform.\n\n"
                f"Thank you for your contribution!\n\n"
                f"Best regards,\nRCGA Team"
            )
        )
    except Publication.DoesNotExist:
        pass


@app.task
def notify_publication_rejected(publication_id):
    """Publication rad etilganda autharga xabar."""
    from apps.publications.models import Publication

    try:
        pub   = Publication.objects.select_related('author').get(id=publication_id)
        user  = pub.author
        if not user:
            return

        title_en = pub.title.get('en', 'Your publication') if isinstance(pub.title, dict) else str(pub.title)
        reason   = pub.rejection_reason or 'No reason provided.'

        create_notification(
            user=user,
            title="Publication Rejected ❌",
            message=f"Your publication '{title_en}' was rejected. Reason: {reason}",
            notif_type='pub_rejected',
            object_id=publication_id,
        )

        send_email_task.delay(
            to_email=user.email,
            subject="[RCGA] Publication review result",
            message=(
                f"Dear {user.full_name},\n\n"
                f"Unfortunately, your publication '{title_en}' was not approved.\n\n"
                f"Reason: {reason}\n\n"
                f"Please revise and resubmit.\n\n"
                f"Best regards,\nRCGA Team"
            )
        )
    except Publication.DoesNotExist:
        pass


@app.task
def notify_admins_new_publication(publication_id):
    """Yangi publication yuklanganda adminlarga xabar."""
    from apps.publications.models import Publication
    from apps.users.models import User

    try:
        pub     = Publication.objects.select_related('author').get(id=publication_id)
        admins  = User.objects.filter(role='admin', is_active=True)
        title_en = pub.title.get('en', 'New publication') if isinstance(pub.title, dict) else str(pub.title)

        for admin in admins:
            create_notification(
                user=admin,
                title="New Publication Pending Review 📄",
                message=f"'{title_en}' by {pub.author.full_name if pub.author else 'Unknown'} needs review.",
                notif_type='pub_pending',
                object_id=publication_id,
            )
    except Publication.DoesNotExist:
        pass


@app.task
def send_event_reminders():
    """
    Celery Beat orqali har kuni ishga tushadi.
    Ertaga bo'ladigan tadbirlar uchun eslatma yuboradi.
    """
    from apps.events.models import Event, EventRegistration
    from django.utils import timezone
    from datetime import timedelta

    tomorrow_start = timezone.now().replace(hour=0, minute=0, second=0) + timedelta(days=1)
    tomorrow_end   = tomorrow_start + timedelta(days=1)

    events = Event.objects.filter(
        is_published=True,
        event_date__gte=tomorrow_start,
        event_date__lt=tomorrow_end,
    )

    for event in events:
        registrations = EventRegistration.objects.filter(event=event).select_related('user')
        title_en = event.title.get('en', 'Event') if isinstance(event.title, dict) else str(event.title)

        for reg in registrations:
            create_notification(
                user=reg.user,
                title="Event Reminder 📅",
                message=f"Reminder: '{title_en}' is tomorrow at {event.event_date.strftime('%H:%M')}.",
                notif_type='event_reminder',
                object_id=event.id,
            )
