from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from customers.models import Customer
from inventory.models import InventoryItem
from datetime import timedelta


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('intake', 'Intake'),
        ('diagnosis', 'Diagnosis'),
        ('awaiting_parts', 'Awaiting Parts'),
        ('in_progress', 'In Progress'),
        ('ready', 'Ready for Pickup'),
        ('delivered', 'Delivered'),
        ('closed', 'Closed'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    ticket_number = models.CharField(max_length=20, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='tickets')
    device_type = models.CharField(max_length=100)
    device_brand = models.CharField(max_length=100, blank=True)
    device_model = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)
    problem_description = models.TextField()
    diagnosis = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='intake')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    estimated_completion = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.ticket_number} - {self.customer.get_full_name()} - {self.device_type}"
    
    def save(self, *args, **kwargs):
        if not self.ticket_number:
            from core.models import NumberSequence
            next_number = NumberSequence.get_next('ticket')
            self.ticket_number = f'TKT-{str(next_number).zfill(6)}'
        super().save(*args, **kwargs)
    
    @property
    def total_parts_cost(self):
        return sum(part.total_cost for part in self.parts.all())
    
    @property
    def total_labor_cost(self):
        return sum(labor.total_cost for labor in self.labor.all())
    
    @property
    def total_cost(self):
        return self.total_parts_cost + self.total_labor_cost
    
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
    unit_cost_snapshot = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.inventory_item.name} x {self.quantity} for {self.ticket.ticket_number}"
    
    @property
    def total_cost(self):
        return self.quantity * self.unit_cost_snapshot
    
    def save(self, *args, **kwargs):
        if not self.unit_cost_snapshot:
            self.unit_cost_snapshot = self.inventory_item.selling_price
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name_plural = 'Ticket parts'


class TicketLabor(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='labor')
    description = models.CharField(max_length=200)
    hours = models.DecimalField(max_digits=5, decimal_places=2)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2)
    technician = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.description} - {self.hours}h for {self.ticket.ticket_number}"
    
    @property
    def total_cost(self):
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
