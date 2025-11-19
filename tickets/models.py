from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from customers.models import Customer
from inventory.models import InventoryItem
from django.utils import timezone
from datetime import timedelta


PRIORITY_CHOICES = [
    ('urgent', 'Urgent'),
    ('high', 'High'),
    ('medium', 'Medium'),
    ('low', 'Low'),
]

STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('in_progress', 'In Progress'),
    ('resolved', 'Resolved'),
    ('completed', 'Completed'),
    ('overdue', 'Overdue'),
]


class Ticket(models.Model):
    ticket_number = models.CharField(max_length=20, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='tickets')
    device_type = models.CharField(max_length=100)
    device_brand = models.CharField(max_length=100, blank=True)
    device_model = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)
    problem_description = models.TextField()
    diagnosis = models.TextField(blank=True)
    
    # new fields for deadline management
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    deadline = models.DateTimeField(null=True, blank=True, db_index=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completion_date = models.DateTimeField(null=True, blank=True)
    is_flagged = models.BooleanField(default=False, db_index=True)
    flagged_date = models.DateTimeField(null=True, blank=True)
    days_allocated = models.IntegerField(null=True, blank=True)
    days_taken = models.IntegerField(null=True, blank=True)
    color_flag = models.CharField(max_length=10, default='green')  # green,yellow,orange,red
    technician = models.ForeignKey('staff.StaffMember', null=True, blank=True, on_delete=models.SET_NULL)

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.ticket_number} - {self.customer.get_full_name()} - {self.device_type}"
    
    def save(self, *args, **kwargs):
        # set default deadline/days_allocated from priority
        if not self.deadline:
            days = {'urgent':1, 'high':3, 'medium':7, 'low':14}.get((self.priority or '').lower(), 7)
            self.deadline = timezone.now() + timedelta(days=days)
            self.days_allocated = days

        # clear flags on completed
        if self.status in ('resolved', 'completed'):
            self.is_flagged = False
            if not self.completion_date:
                self.completion_date = timezone.now()
            # calculate days_taken when completing
            if self.completion_date:
                start = self.started_at or getattr(self, 'created_at', None) or timezone.now()
                self.days_taken = max(0, (self.completion_date - start).days)

        # auto-flag overdue
        now = timezone.now()
        if self.deadline and now > self.deadline and self.status not in ('resolved', 'completed'):
            self.is_flagged = True
            self.status = 'overdue'
            if not self.flagged_date:
                self.flagged_date = now

        # recalc color flag
        self._calculate_color_flag(now)

        super().save(*args, **kwargs)

    def _calculate_color_flag(self, now=None):
        if now is None:
            now = timezone.now()

        # completed -> compare days_taken to allocated
        if self.status in ('resolved','completed') and self.days_taken is not None and self.days_allocated:
            d = self.days_taken
            a = self.days_allocated
            if d <= a:
                self.color_flag = 'green'
            elif d <= a + 2:
                self.color_flag = 'yellow'
            elif d <= a + 5:
                self.color_flag = 'orange'
            else:
                self.color_flag = 'red'
            return

        # in-progress / pending -> based on time to deadline
        if not self.deadline:
            self.color_flag = 'green'
            return

        days_left = (self.deadline - now).days
        if days_left < 0:
            self.color_flag = 'red'
        elif days_left == 0:
            self.color_flag = 'orange'
        elif days_left <= 2:
            self.color_flag = 'yellow'
        else:
            self.color_flag = 'green'

    def days_until_deadline(self):
        if not self.deadline:
            return None
        return (self.deadline - timezone.now()).days

    def is_overdue(self):
        return bool(self.deadline and timezone.now() > self.deadline and self.status not in ('resolved','completed'))

    def is_approaching_deadline(self, days=2):
        if not self.deadline or self.status in ('resolved','closed'):
            return False
        delta = self.deadline - timezone.now()
        return 0 <= delta.total_seconds() <= days * 86400
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ticket_number']),
            models.Index(fields=['status']),
            models.Index(fields=['-created_at']),
        ]


class TicketPart(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='parts')
    inventory_item = models.ForeignKey(InventoryItem, on_delete=models.PROTECT)
    quantity = models.IntegerField(default=1)
    unit_cost_snapshot = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.inventory_item.name} x {self.quantity} for {self.ticket.ticket_number}"
    
    @property
    def total_cost(self):
        if self.unit_cost_snapshot is None or self.quantity is None:
            return 0
        return self.quantity * self.unit_cost_snapshot
    
    def save(self, *args, **kwargs):
        if not self.unit_cost_snapshot or self.unit_cost_snapshot == 0:
            self.unit_cost_snapshot = self.inventory_item.selling_price
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name_plural = 'Ticket parts'


class TicketLabor(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='labor')
    description = models.CharField(max_length=200)
    hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    technician = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.description} - {self.hours}h for {self.ticket.ticket_number}"
    
    @property
    def total_cost(self):
        if self.hours is None or self.hourly_rate is None:
            return 0
        return self.hours * self.hourly_rate
    
    class Meta:
        verbose_name_plural = 'Ticket labor'


class TicketAttachment(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='attachments')
    file = models.ImageField(upload_to='ticket_photos/%Y/%m/%d/')
    description = models.CharField(max_length=200, blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Attachment for {self.ticket.ticket_number}"
    
    class Meta:
        ordering = ['-created_at']


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='appointments', null=True, blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='appointments')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='appointments')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    appointment_date = models.DateTimeField()
    duration_minutes = models.IntegerField(default=60)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    location = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} - {self.customer.get_full_name()} on {self.appointment_date.strftime('%Y-%m-%d %H:%M')}"
    
    def clean(self):
        super().clean()
        if self.appointment_date and self.duration_minutes and self.status not in ['completed', 'cancelled']:
            end_time = self.appointment_date + timedelta(minutes=self.duration_minutes)
            
            overlapping_query = Appointment.objects.filter(
                status__in=['scheduled', 'confirmed', 'in_progress']
            ).exclude(pk=self.pk if self.pk else None)
            
            if self.assigned_to:
                technician_conflicts = overlapping_query.filter(
                    assigned_to=self.assigned_to,
                    appointment_date__lt=end_time,
                    appointment_date__gte=self.appointment_date - timedelta(minutes=1440)
                )
                for appt in technician_conflicts:
                    appt_end = appt.appointment_date + timedelta(minutes=appt.duration_minutes)
                    if not (end_time <= appt.appointment_date or self.appointment_date >= appt_end):
                        raise ValidationError(
                            f'Technician {self.assigned_to.get_full_name()} has a conflicting appointment at {appt.appointment_date.strftime("%Y-%m-%d %H:%M")}'
                        )
            
            customer_conflicts = overlapping_query.filter(
                customer=self.customer,
                appointment_date__lt=end_time,
                appointment_date__gte=self.appointment_date - timedelta(minutes=1440)
            )
            for appt in customer_conflicts:
                appt_end = appt.appointment_date + timedelta(minutes=appt.duration_minutes)
                if not (end_time <= appt.appointment_date or self.appointment_date >= appt_end):
                    raise ValidationError(
                        f'Customer {self.customer.get_full_name()} already has an appointment at {appt.appointment_date.strftime("%Y-%m-%d %H:%M")}'
                    )
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['appointment_date']
        indexes = [
            models.Index(fields=['appointment_date']),
            models.Index(fields=['status']),
        ]
