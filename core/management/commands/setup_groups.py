from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

class Command(BaseCommand):
    help = 'Setup user groups with permissions'

    def handle(self, *args, **options):
        # Create groups
        technician_group, _ = Group.objects.get_or_create(name='Technician')
        manager_group, _ = Group.objects.get_or_create(name='Manager')
        admin_group, _ = Group.objects.get_or_create(name='Admin')
        
        # Get permissions
        content_type = ContentType.objects.get_for_model(DocumentUpload)
        
        # Technician permissions
        tech_perms = Permission.objects.filter(
            codename__in=['view_documentupload', 'view_ticket', 'change_ticket'],
            content_type__app_label='core'
        )
        technician_group.permissions.set(tech_perms)
        
        # Manager permissions
        manager_perms = Permission.objects.filter(
            codename__in=[
                'view_documentupload', 'add_documentupload', 'change_documentupload', 'delete_documentupload',
                'view_ticket', 'add_ticket', 'change_ticket', 'delete_ticket',
                'view_staffmember', 'add_staffmember', 'change_staffmember'
            ]
        )
        manager_group.permissions.set(manager_perms)
        
        # Admin permissions (all)
        all_perms = Permission.objects.all()
        admin_group.permissions.set(all_perms)
        
        self.stdout.write(self.style.SUCCESS('Groups created successfully'))