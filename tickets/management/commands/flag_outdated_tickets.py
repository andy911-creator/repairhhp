from django.core.management.base import BaseCommand
from django.utils import timezone
from tickets.models import Ticket

class Command(BaseCommand):
    help = 'Flag overdue tickets and create flagged_date'

    def handle(self, *args, **options):
        now = timezone.now()
        qs = Ticket.objects.filter(deadline__lt=now).exclude(status__in=['resolved', 'completed']).exclude(is_flagged=True)
        count = 0
        for t in qs:
            t.is_flagged = True
            t.status = 'overdue'
            t.flagged_date = now
            t.save(update_fields=['is_flagged', 'status', 'flagged_date', 'color_flag'])
            self.stdout.write(self.style.WARNING(f'Flagged ticket {t.pk}'))
            count += 1
        self.stdout.write(self.style.SUCCESS(f'Flagged {count} ticket(s)'))