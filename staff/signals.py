from django.db.models.signals import pre_delete
from django.dispatch import receiver
from .models import StaffMember
import os


@receiver(pre_delete, sender=StaffMember)
def delete_staff_photo(sender, instance, **kwargs):
    """
    Delete staff member's photo file when the staff member is deleted.
    """
    if instance.photo:
        if os.path.isfile(instance.photo.path):
            os.remove(instance.photo.path)