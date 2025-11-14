from django.contrib import admin
from .models import Ticket, TicketPart, TicketLabor, TicketAttachment, Appointment


class TicketPartInline(admin.TabularInline):
    model = TicketPart
    extra = 0
    readonly_fields = ['total_cost']


class TicketLaborInline(admin.TabularInline):
    model = TicketLabor
    extra = 0
    readonly_fields = ['total_cost']


class TicketAttachmentInline(admin.TabularInline):
    model = TicketAttachment
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_number', 'customer', 'device_type', 'status', 'priority', 'assigned_to', 'created_at']
    list_filter = ['status', 'priority', 'created_at']
    search_fields = ['ticket_number', 'customer__first_name', 'customer__last_name', 'device_type', 'device_brand']
    readonly_fields = ['ticket_number', 'created_at', 'updated_at', 'total_cost']
    inlines = [TicketPartInline, TicketLaborInline, TicketAttachmentInline]
    
    fieldsets = (
        ('Ticket Information', {
            'fields': ('ticket_number', 'customer', 'status', 'priority', 'assigned_to')
        }),
        ('Device Information', {
            'fields': ('device_type', 'device_brand', 'device_model', 'serial_number')
        }),
        ('Details', {
            'fields': ('problem_description', 'diagnosis', 'notes', 'estimated_completion')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'completed_at')
        }),
        ('Costs', {
            'fields': ('total_cost',)
        }),
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'customer', 'appointment_date', 'assigned_to', 'status', 'created_at']
    list_filter = ['status', 'appointment_date']
    search_fields = ['title', 'customer__first_name', 'customer__last_name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Appointment Information', {
            'fields': ('title', 'customer', 'ticket', 'assigned_to', 'status')
        }),
        ('Schedule', {
            'fields': ('appointment_date', 'duration_minutes', 'location')
        }),
        ('Details', {
            'fields': ('description', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )
