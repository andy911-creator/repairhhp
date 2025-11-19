from django.apps import AppConfig


class StaffConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'staff'
    verbose_name = 'Staff Management'
    
    def ready(self):
        """Import signals when app is ready."""
        import staff.signals  # noqa