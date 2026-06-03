from django.db import models
from apps.core.models import TimeStampedModel
from apps.core.utils import generate_upload_path


class NewsTag(TimeStampedModel):
    """Yangiliklar uchun teglar."""
    name = models.JSONField()       # {"en": "Climate", "ru": "Климат"}
    slug = models.SlugField(unique=True)

    class Meta:
        db_table = 'news_tags'

    def __str__(self):
        name = self.name
        return name.get('en', '') if isinstance(name, dict) else str(name)


class News(TimeStampedModel):
    """
    Yangiliklar va e'lonlar moduli.
    Admin tomonidan yaratiladi, ko'p tillilik bor.
    """

    class NewsType(models.TextChoices):
        NEWS         = 'news',         'News'
        ANNOUNCEMENT = 'announcement', 'Announcement'
        PRESS        = 'press',        'Press Release'
        BLOG         = 'blog',         'Blog Post'

    class Status(models.TextChoices):
        DRAFT     = 'draft',     'Draft'
        PUBLISHED = 'published', 'Published'
        ARCHIVED  = 'archived',  'Archived'

    # Ko'p tilli maydonlar
    title   = models.JSONField()            # {"en": "...", "ru": "...", "uz": "..."}
    excerpt = models.JSONField(default=dict)  # Qisqa tavsif (preview uchun)
    body    = models.JSONField(default=dict)  # To'liq matn

    # Meta
    news_type    = models.CharField(max_length=20, choices=NewsType.choices, default=NewsType.NEWS)
    status       = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    tags = models.ManyToManyField('NewsTag', db_table='news_news_tags_relation', blank=True)
    cover_image  = models.ImageField(upload_to=generate_upload_path, null=True, blank=True)

    # Author
    author       = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='news_articles'
    )

    # SEO
    slug         = models.SlugField(max_length=200, unique=True, blank=True)

    # Publish
    published_at = models.DateTimeField(null=True, blank=True)
    is_featured  = models.BooleanField(default=False)   # Bosh sahifada highlight

    # Stats
    views_count  = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'news'
        ordering = ['-published_at', '-created_at']
        verbose_name_plural = 'News'

    def __str__(self):
        title = self.title
        return title.get('en', '') if isinstance(title, dict) else str(title)

    def save(self, *args, **kwargs):
        # Slug avtomatik yaratish
        if not self.slug:
            import uuid
            self.slug = str(uuid.uuid4())[:8]
        super().save(*args, **kwargs)
