from django.contrib import admin
from .models import Invoice, Payment


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'ticket', 'total', 'amount_paid', 'balance_due', 'is_paid', 'created_at']
    list_filter = ['created_at']
    search_fields = ['invoice_number', 'ticket__ticket_number', 'ticket__customer__first_name', 'ticket__customer__last_name']
    readonly_fields = ['invoice_number', 'subtotal', 'tax_amount', 'total', 'created_at', 'amount_paid', 'balance_due']
    inlines = [PaymentInline]
    
    fieldsets = (
        ('Invoice Information', {
            'fields': ('invoice_number', 'ticket', 'created_by')
        }),
        ('Amounts', {
            'fields': ('subtotal', 'tax_rate', 'tax_amount', 'discount_amount', 'total')
        }),
        ('Payment Status', {
            'fields': ('amount_paid', 'balance_due')
        }),
        ('Additional', {
            'fields': ('notes', 'created_at')
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['invoice', 'amount', 'payment_method', 'created_at', 'created_by']
    list_filter = ['payment_method', 'created_at']
    search_fields = ['invoice__invoice_number', 'transaction_reference']
    readonly_fields = ['created_at']
