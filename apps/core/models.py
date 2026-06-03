import uuid
from django.db import models


class TimeStampedModel(models.Model):
    """
    Barcha modellar uchun asosiy klass.
    created_at va updated_at avtomatik qo'shiladi.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
