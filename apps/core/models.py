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


# ==========================================
# ChatGPT TALAB QILGAN YANGI MODELLAR (TOR)
# MULTILINGUAL (JSONFIELD) COVERS
# ==========================================

class CompanyProfile(TimeStampedModel):
    """
    About RCGA moduli (Vision, Mission, Governance, About).
    Admin paneldan dinamik boshqariladi (CMS section).
    Multilingual support qo'shildi.
    """
    SECTION_CHOICES = [
        ('about', 'About RCGA'),
        ('vision', 'Vision'),
        ('mission', 'Mission'),
        ('governance', 'Governance'),
    ]
    section = models.CharField(max_length=20, choices=SECTION_CHOICES, unique=True)

    # ChatGPT e'tirozi bo'yicha JSONField formatiga o'tkazildi: {"en": "...", "ru": "...", "uz": "..."}
    title = models.JSONField(default=dict, help_text='Format: {"en": "Title", "ru": "Заголовок"}')
    content = models.JSONField(default=dict, help_text='Format: {"en": "Content", "ru": "Текст"}')

    class Meta:
        db_table = 'core_company_profile'
        verbose_name = 'Company Profile'
        verbose_name_plural = 'Company Profiles'

    def __str__(self):
        return self.get_section_display()


class Project(TimeStampedModel):
    """
    Project Portfolio moduli (Ongoing Initiatives, Completed Projects).
    Multilingual support qo'shildi.
    """
    STATUS_CHOICES = [
        ('ongoing', 'Ongoing Initiative'),
        ('completed', 'Completed Project'),
    ]

    # Ko'p tilli JSONField formatiga o'tkazildi
    title = models.JSONField(default=dict, help_text='Format: {"en": "Project Name", "ru": "Название"}')
    description = models.JSONField(default=dict, help_text='Format: {"en": "Description", "ru": "Описание"}')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ongoing')
    budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        db_table = 'core_projects'
        verbose_name = 'Project'
        verbose_name_plural = 'Projects'
        ordering = ['-start_date']

    def __str__(self):
        # Admin panelda string qaytarishda xatolik bo'lmasligi uchun xavfsiz get()
        if isinstance(self.title, dict):
            return self.title.get('en', 'Untitled Project')
        return str(self.title)


class FundingOpportunity(TimeStampedModel):
    """
    Funding Opportunities moduli.
    Grantlar va moliyaviy imkoniyatlarni saqlaydi.
    Multilingual support qo'shildi.
    """

    # Ko'p tilli JSONField formatiga o'tkazildi
    title = models.JSONField(default=dict, help_text='Format: {"en": "Grant Title", "ru": "Название гранта"}')
    description = models.JSONField(default=dict, help_text='Format: {"en": "Description", "ru": "Описание"}')

    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    deadline = models.DateField()
    application_link = models.URLField(blank=True, null=True)

    class Meta:
        db_table = 'core_funding_opportunities'
        verbose_name = 'Funding Opportunity'
        verbose_name_plural = 'Funding Opportunities'
        ordering = ['-deadline']

    def __str__(self):
        if isinstance(self.title, dict):
            return self.title.get('en', 'Untitled Funding Opportunity')
        return str(self.title)