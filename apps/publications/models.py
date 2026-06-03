from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel
from apps.core.utils import generate_upload_path

User = get_user_model()


class Category(TimeStampedModel):
    """Maqolalar kategoriyasi. JSONB orqali ko'p tilli."""
    name = models.JSONField()   # {"en": "Climate-Smart", "ru": "Климатически умный"}
    slug = models.SlugField(unique=True)

    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'Categories'

    def __str__(self):
        name = self.name
        return name.get('en', '') if isinstance(name, dict) else str(name)


class Publication(TimeStampedModel):
    """
    Knowledge Repository asosiy modeli.
    Ilmiy maqolalar, qo'llanmalar, multimedia resurslar.
    """

    class Status(models.TextChoices):
        DRAFT     = 'draft',     'Draft'
        PENDING   = 'pending',   'Pending Review'
        PUBLISHED = 'published', 'Published'
        REJECTED  = 'rejected',  'Rejected'

    class ResourceType(models.TextChoices):
        PAPER      = 'paper',      'Research Paper'
        POLICY     = 'policy',     'Policy Brief'
        GUIDELINE  = 'guideline',  'Technical Guideline'
        TRAINING   = 'training',   'Training Material'
        CASE_STUDY = 'case_study', 'Case Study'
        REPORT     = 'report',     'Project Report'
        VIDEO      = 'video',      'Video / Webinar'
        OTHER      = 'other',      'Other'

    # Ko'p tilli maydonlar (JSONB)
    title       = models.JSONField()            # {"en": "...", "ru": "..."}
    description = models.JSONField(default=dict)

    # Meta
    resource_type = models.CharField(max_length=20, choices=ResourceType.choices, default=ResourceType.PAPER)
    category      = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='publications')
    tags          = models.JSONField(default=list)   # ["climate", "water", ...]
    language      = models.CharField(max_length=10, default='en')  # Asl til

    # Fayl
    file          = models.FileField(upload_to=generate_upload_path, null=True, blank=True)
    thumbnail     = models.ImageField(upload_to=generate_upload_path, null=True, blank=True)
    external_url  = models.URLField(blank=True)   # Tashqi link (Youtube va h.k.)

    # Relations
    author        = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='publications')

    # Workflow
    status            = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    rejection_reason  = models.TextField(blank=True)
    published_at      = models.DateTimeField(null=True, blank=True)

    # Stats
    downloads_count = models.PositiveIntegerField(default=0)
    views_count     = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'publications'
        ordering = ['-created_at']

    def __str__(self):
        title = self.title
        return title.get('en', '') if isinstance(title, dict) else str(title)


class PublicationDownload(models.Model):
    """Yuklab olishlarni kuzatish (analytics uchun)."""
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='downloads')
    user        = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    ip_address  = models.GenericIPAddressField(null=True, blank=True)
    downloaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'publication_downloads'
