from django.db import models
from django.conf import settings
from tickets.models import Ticket


class Invoice(models.Model):
    invoice_number = models.CharField(max_length=20, unique=True, editable=False)
    ticket = models.OneToOneField(Ticket, on_delete=models.PROTECT, related_name='invoice')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    
    def __str__(self):
        return f"{self.invoice_number} - {self.ticket.customer.get_full_name()}"
    
    def save(self, *args, **kwargs):
        self.subtotal = self.ticket.total_cost
        self.tax_amount = self.subtotal * (self.tax_rate / 100)
        self.total = self.subtotal + self.tax_amount - self.discount_amount
        
        if not self.invoice_number:
            from core.models import NumberSequence
            next_number = NumberSequence.get_next('invoice')
            self.invoice_number = f'INV-{str(next_number).zfill(6)}'
        
        super().save(*args, **kwargs)
    
    @property
    def amount_paid(self):
        return sum(payment.amount for payment in self.payments.all())
    
    @property
    def balance_due(self):
        return self.total - self.amount_paid
    
    @property
    def is_paid(self):
        return self.balance_due <= 0
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['invoice_number']),
            models.Index(fields=['-created_at']),
        ]


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('card', 'Credit/Debit Card'),
        ('check', 'Check'),
        ('transfer', 'Bank Transfer'),
    ]
    
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    transaction_reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    
    def __str__(self):
        return f"Payment of ${self.amount} for {self.invoice.invoice_number}"
    
    class Meta:
        ordering = ['-created_at']
