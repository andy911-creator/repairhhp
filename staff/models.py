from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _
from django.urls import reverse
from .storage import StaffPhotoStorage


class StaffMember(models.Model):
    """Model representing staff members across different departments."""
    
    DEPARTMENT_CHOICES = [
        ('hr', _('HR')),
        ('management', _('Management')),
        ('tech_phones', _('Technicians - Phones & Accessories')),
        ('tech_home', _('Technicians - Home Appliances')),
    ]
    
    # User relationship
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='staff_profile',
        help_text=_('Associated user account for this staff member')
    )
    
    # Personal information
    first_name = models.CharField(
        max_length=100,
        help_text=_('Staff member first name')
    )
    last_name = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Staff member last name')
    )
    email = models.EmailField(
        blank=True,
        help_text=_('Contact email address')
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        help_text=_('Contact phone number')
    )
    
    # Professional information
    department = models.CharField(
        max_length=50,
        choices=DEPARTMENT_CHOICES,
        db_index=True,
        help_text=_('Department this staff member belongs to')
    )
    title = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Job title or position')
    )
    hire_date = models.DateField(
        null=True,
        blank=True,
        help_text=_('Date when staff member was hired')
    )
    
    # Media and description
    photo = models.ImageField(
        upload_to='staff_photos/%Y/%m/%d/',
        storage=StaffPhotoStorage(),
        null=True,
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'webp'])
        ],
        help_text=_('Staff member photo (JPG, PNG, or WebP)')
    )
    bio = models.TextField(
        blank=True,
        help_text=_('Brief biography or description')
    )
    
    # Status and tracking
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text=_('Whether this staff member is currently active')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['last_name', 'first_name']
        verbose_name = _('Staff Member')
        verbose_name_plural = _('Staff Members')
        indexes = [
            models.Index(fields=['department', 'is_active']),
            models.Index(fields=['-created_at']),
        ]
        constraints = [
            models.CheckConstraint(
                check=~models.Q(first_name=''),
                name='first_name_not_empty'
            )
        ]
    
    def __str__(self):
        return self.get_full_name()
    
    def get_absolute_url(self):
        """Return the URL for this staff member's detail page."""
        return reverse('staff:detail', kwargs={'pk': self.pk})
    
    def get_full_name(self):
        """Return the full name of the staff member."""
        return f"{self.first_name} {self.last_name}".strip() or self.first_name
    
    def get_department_display_short(self):
        """Return shortened department name for display."""
        short_names = {
            'hr': 'HR',
            'management': 'Management',
            'tech_phones': 'Tech (Phones)',
            'tech_home': 'Tech (Home)',
        }
        return short_names.get(self.department, self.get_department_display())
    
    @property
    def has_photo(self):
        """Check if staff member has a photo."""
        return bool(self.photo)