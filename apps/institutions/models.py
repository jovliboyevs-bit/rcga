from django.db import models
from apps.core.models import TimeStampedModel
from apps.core.utils import generate_upload_path


class Country(TimeStampedModel):
    """
    CAREC davlatlari: O'zbekiston, Qozogiston, Qirg'iziston,
    Tojikiston, Turkmaniston, Ozarbayjon, Xitoy, Mo'g'uliston, Pokiston, Afg'oniston
    """
    name = models.JSONField()           # {"en": "Uzbekistan", "ru": "Узбекистан", "uz": "O'zbekiston"}
    code = models.CharField(max_length=3, unique=True)   # UZ, KZ, KG ...
    flag = models.ImageField(upload_to=generate_upload_path, null=True, blank=True)

    class Meta:
        db_table  = 'countries'
        verbose_name_plural = 'Countries'
        ordering  = ['code']

    def __str__(self):
        name = self.name
        return name.get('en', '') if isinstance(name, dict) else str(name)


class Institution(TimeStampedModel):
    """
    Partner universitetlar va tadqiqot markazlari.
    """

    class InstitutionType(models.TextChoices):
        UNIVERSITY  = 'university',  'University'
        RESEARCH    = 'research',    'Research Center'
        MINISTRY    = 'ministry',    'Ministry / Government'
        NGO         = 'ngo',         'NGO / International Org'
        OTHER       = 'other',       'Other'

    # Ko'p tilli maydonlar
    name        = models.JSONField()            # {"en": "...", "ru": "..."}
    description = models.JSONField(default=dict)
    short_name  = models.CharField(max_length=50, blank=True)   # TATU, NUUz ...

    # Ma'lumotlar
    institution_type = models.CharField(
        max_length=20,
        choices=InstitutionType.choices,
        default=InstitutionType.UNIVERSITY
    )
    country     = models.ForeignKey(
        Country,
        on_delete=models.SET_NULL,
        null=True,
        related_name='institutions'
    )
    city        = models.JSONField(default=dict)    # {"en": "Tashkent", "ru": "Ташкент"}

    # Kontakt
    website     = models.URLField(blank=True)
    email       = models.EmailField(blank=True)
    phone       = models.CharField(max_length=30, blank=True)
    address     = models.JSONField(default=dict)

    # Media
    logo        = models.ImageField(upload_to=generate_upload_path, null=True, blank=True)
    cover_image = models.ImageField(upload_to=generate_upload_path, null=True, blank=True)

    # Status
    is_active   = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)   # Bosh sahifada ko'rsatish

    class Meta:
        db_table = 'institutions'
        ordering = ['short_name']

    def __str__(self):
        return self.short_name or str(self.name)

    @property
    def members_count(self):
        return self.members.filter(is_active=True).count()


class InstitutionMember(TimeStampedModel):
    """
    Institutdan platformaga a'zo bo'lgan foydalanuvchilar.
    User va Institution orasidagi bog'liq (many-to-many o'rniga).
    """
    from django.contrib.auth import get_user_model

    institution = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name='members')
    user        = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='institution_memberships'
    )
    position    = models.CharField(max_length=100, blank=True)   # "Professor", "Dean" ...
    is_active   = models.BooleanField(default=True)

    class Meta:
        db_table      = 'institution_members'
        unique_together = ['institution', 'user']

    def __str__(self):
        return f"{self.user} → {self.institution}"
