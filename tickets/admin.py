from django.contrib import admin
from django.utils.html import format_html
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
    inlines = [TicketPartInline, TicketLaborInline, TicketAttachmentInline]
    list_display = ('ticket_number', 'customer', 'status', 'priority', 'total_cost', 'is_flagged')
    search_fields = ('ticket_number', 'customer__first_name', 'customer__last_name')
    list_filter = ('status', 'priority', 'is_flagged', 'created_at')
    readonly_fields = ('total_cost',)

    def total_cost(self, obj):
        """
        Admin read-only helper to show aggregated cost.
        Works even if Ticket model has no direct field named 'total_cost'.
        """
        total = 0
        # Sum TicketPart.total_cost if related name is default
        try:
            parts_qs = obj.ticketpart_set.all()
            for p in parts_qs:
                total += getattr(p, 'total_cost', 0) or 0
        except Exception:
            pass

        # Sum TicketLabor.total_cost if related name is default
        try:
            labor_qs = obj.ticketlabor_set.all()
            for l in labor_qs:
                total += getattr(l, 'total_cost', 0) or 0
        except Exception:
            pass

        # If Ticket has its own total_cost attribute/field, prefer that
        model_total = getattr(obj, 'total_cost', None)
        if model_total is not None:
            try:
                total = float(model_total)
            except Exception:
                pass

        return f"${total:,.2f}"
    total_cost.short_description = 'Total Cost'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'customer', 'appointment_date', 'assigned_to', 'status', 'created_at')
    search_fields = ('title', 'customer__first_name', 'customer__last_name', 'description')
    list_filter = ('status', 'appointment_date')
    readonly_fields = ('created_at',)

    def assigned_to(self, obj):
        """Return a readable name for the appointment assignee (robust to different field names)."""
        # Try common names on the model: technician, assigned_to, staff, user
        tech = getattr(obj, 'technician', None) or getattr(obj, 'assigned_to', None) or getattr(obj, 'staff', None)
        if not tech:
            return "Unassigned"
        # If it's a user-like object expose full name when available
        if hasattr(tech, 'get_full_name'):
            name = tech.get_full_name()
            if name:
                return name
        # common attribute names
        return getattr(tech, 'name', None) or getattr(tech, 'display_name', None) or str(tech)
    assigned_to.short_description = 'Assigned To'
