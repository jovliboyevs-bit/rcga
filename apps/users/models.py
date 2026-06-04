import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    """Custom manager - email bilan login qilish uchun."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email majburiy!')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', User.Role.ADMIN)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    RCGA platformasi uchun Custom User Model.
    Username o'rniga email ishlatiladi.
    """

    class Role(models.TextChoices):
        ADMIN               = 'admin',               'Super Admin'
        RESEARCHER          = 'researcher',          'Researcher / Lecturer'
        STUDENT             = 'student',             'Student'
        FARMER              = 'farmer',              'Farmer'
        MINISTRY            = 'ministry',            'Ministry Official'
        PRIVATE_SECTOR      = 'private_sector',      'Private Sector Representative'
        DEVELOPMENT_PARTNER = 'development_partner', 'Development Partner'
        UNIVERSITY          = 'university',          'University Representative'
        USER                = 'user',                'Public User'

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email        = models.EmailField(unique=True)
    first_name   = models.CharField(max_length=100)
    last_name    = models.CharField(max_length=100)
    organization = models.CharField(max_length=255, blank=True)  # Qaysi universitetdan
    country      = models.CharField(max_length=100, blank=True)  # CAREC davlatlari
    bio          = models.TextField(blank=True)
    avatar       = models.ImageField(upload_to='avatars/', null=True, blank=True)

    role         = models.CharField(
        max_length=30,  # Rollar nomi uzunroq bo'lgani uchun uzunlik 30 ga oshirildi
        choices=Role.choices,
        default=Role.USER
    )

    is_active    = models.BooleanField(default=True)
    is_staff     = models.BooleanField(default=False)   # Admin panelga kirish
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_researcher(self):
        return self.role == self.Role.RESEARCHER


# --- ENTERPRISE RBAC (Ruxsatnomalar) UCHUN CUSTOM PERMISSIONLAR ---
class IsAdminUserRole(object):
    """Faqat Admin rollar uchun ruxsat."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == User.Role.ADMIN

class IsResearcherRole(object):
    """Faqat Researcher rollar uchun ruxsat."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == User.Role.RESEARCHER