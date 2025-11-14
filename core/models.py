from django.contrib.auth.models import AbstractUser
from django.db import models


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
