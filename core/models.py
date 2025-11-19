from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('technician', 'Technician'),
        ('frontdesk', 'Front Desk'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='frontdesk')
    phone = models.CharField(max_length=20, blank=True)
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"
    
    def is_admin(self):
        return self.role == 'admin' or self.is_superuser
    
    def is_manager(self):
        return self.role in ['admin', 'manager'] or self.is_superuser
    
    def is_technician(self):
        return self.role == 'technician'
    
    class Meta:
        ordering = ['last_name', 'first_name']


class NumberSequence(models.Model):
    name = models.CharField(max_length=50, unique=True, primary_key=True)
    current_value = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.name}: {self.current_value}"
    
    @classmethod
    def get_next(cls, sequence_name):
        from django.db import transaction
        with transaction.atomic():
            sequence, created = cls.objects.select_for_update().get_or_create(
                name=sequence_name,
                defaults={'current_value': 0}
            )
            sequence.current_value += 1
            sequence.save()
            return sequence.current_value


class DocumentUpload(models.Model):
    """Model for uploading and managing job cards, service orders, etc."""
    
    DOCUMENT_TYPES = [
        ('jobcard', _('Job Card')),
        ('service_order', _('Service Order')),
        ('invoice', _('Invoice')),
        ('report', _('Report')),
    ]
    
    FILE_FORMATS = [
        ('pdf', 'PDF'),
        ('xlsx', 'Excel Spreadsheet'),
        ('csv', 'CSV'),
    ]
    
    title = models.CharField(max_length=200, help_text=_('Document title'))
    document_type = models.CharField(
        max_length=50,
        choices=DOCUMENT_TYPES,
        help_text=_('Type of document')
    )
    file = models.FileField(
        upload_to='documents/%Y/%m/%d/',
        validators=[
            FileExtensionValidator(allowed_extensions=['pdf', 'xlsx', 'xls', 'csv'])
        ],
        help_text=_('Upload PDF, Excel, or CSV files only')
    )
    file_format = models.CharField(
        max_length=10,
        choices=FILE_FORMATS,
        help_text=_('File format')
    )
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='documents_uploaded'
    )
    description = models.TextField(blank=True, help_text=_('Optional description'))
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_template = models.BooleanField(default=False, help_text=_('Mark as template for reuse'))
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = _('Document Upload')
        verbose_name_plural = _('Document Uploads')
    
    def __str__(self):
        return f"{self.title} ({self.get_document_type_display()})"
    
    def get_file_size_mb(self):
        """Return file size in MB."""
        return round(self.file.size / (1024 * 1024), 2)
