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
# ==========================================

class CompanyProfile(TimeStampedModel):
    """
    About RCGA moduli (Vision, Mission, Governance, About).
    Admin paneldan dinamik boshqariladi (CMS section).
    """
    SECTION_CHOICES = [
        ('about', 'About RCGA'),
        ('vision', 'Vision'),
        ('mission', 'Mission'),
        ('governance', 'Governance'),
    ]
    section = models.CharField(max_length=20, choices=SECTION_CHOICES, unique=True)
    title = models.CharField(max_length=255)
    content = models.TextField()

    class Meta:
        db_table = 'core_company_profile'
        verbose_name = 'Company Profile'
        verbose_name_plural = 'Company Profiles'

    def __str__(self):
        return self.get_section_display()


class Project(TimeStampedModel):
    """
    Project Portfolio moduli (Ongoing Initiatives, Completed Projects).
    """
    STATUS_CHOICES = [
        ('ongoing', 'Ongoing Initiative'),
        ('completed', 'Completed Project'),
    ]
    title = models.CharField(max_length=255)
    description = models.TextField()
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
        return self.title


class FundingOpportunity(TimeStampedModel):
    """
    Funding Opportunities moduli.
    Grantlar va moliyaviy imkoniyatlarni saqlaydi.
    """
    title = models.CharField(max_length=255)
    description = models.TextField()
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    deadline = models.DateField()
    application_link = models.URLField(blank=True, null=True)

    class Meta:
        db_table = 'core_funding_opportunities'
        verbose_name = 'Funding Opportunity'
        verbose_name_plural = 'Funding Opportunities'
        ordering = ['-deadline']

    def __str__(self):
        return self.title