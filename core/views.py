from django.shortcuts import render, redirect, get_object_or_404
from django.http import FileResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required, permission_required
from django.views.generic import ListView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils import timezone
from django.db.models import Q, Count, F
from datetime import timedelta
from io import BytesIO
from .models import DocumentUpload
from .forms import DocumentUploadForm

# ReportLab imports
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

# Import models
try:
    from tickets.models import Ticket
except ImportError:
    Ticket = None

try:
    from customers.models import Customer
except ImportError:
    Customer = None

# Import openpyxl for Excel
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment


# ===== Dashboard View (Enhanced) =====

@login_required
def dashboard(request):
    """Enhanced dashboard with comprehensive statistics and widgets."""
    
    today = timezone.now().date()
    now = timezone.now()
    
    # Basic Statistics
    tickets_count = Ticket.objects.count() if Ticket else 0
    active_tickets = Ticket.objects.filter(
        status__in=['open', 'in_progress', 'pending']
    ).count() if Ticket else 0
    customers_count = Customer.objects.count() if Customer else 0
    
    # Low stock items (customize based on your inventory model)
    low_stock_items = 0
    try:
        from inventory.models import InventoryItem
        low_stock_items = InventoryItem.objects.filter(
            quantity__lte=F('min_quantity')
        ).count()
    except:
        pass
    
    # Deadline counts
    overdue_count = 0
    approaching_count = 0
    ontrack_count = 0
    
    if Ticket:
        overdue_count = Ticket.objects.filter(
            deadline__lt=now,
            status__in=['open', 'in_progress', 'pending']
        ).count()
        
        approaching_count = Ticket.objects.filter(
            deadline__gte=now,
            deadline__lte=now + timedelta(days=2),
            status__in=['open', 'in_progress', 'pending']
        ).count()
        
        ontrack_count = Ticket.objects.filter(
            deadline__gt=now + timedelta(days=2),
            status__in=['open', 'in_progress', 'pending']
        ).count()
    
    # Flagged/Priority tickets with color codes
    tickets = []
    if Ticket:
        tickets = Ticket.objects.filter(
            Q(is_flagged=True) | Q(deadline__isnull=False)
        ).select_related('customer').order_by('deadline')[:6]
        
        # Add color flags and days until deadline
        for ticket in tickets:
            if ticket.deadline:
                days_until = (ticket.deadline - now).days
                ticket.days_until_deadline = days_until
                
                # Color flag logic
                if days_until < 0:
                    ticket.color_flag = 'red'
                elif days_until == 0:
                    ticket.color_flag = 'orange'
                elif days_until == 1:
                    ticket.color_flag = 'yellow'
                else:
                    ticket.color_flag = 'green'
            else:
                ticket.days_until_deadline = None
                ticket.color_flag = 'blue'
    
    # Recent tickets
    recent_tickets = []
    if Ticket:
        recent_tickets = Ticket.objects.select_related(
            'customer'
        ).order_by('-created_at')[:10]
    
    # Today's activity
    new_tickets_today = 0
    completed_today = 0
    
    if Ticket:
        new_tickets_today = Ticket.objects.filter(
            created_at__date=today
        ).count()
        
        completed_today = Ticket.objects.filter(
            status='completed',
            updated_at__date=today
        ).count()
    
    # Notifications count
    notifications_count = overdue_count + (1 if low_stock_items > 0 else 0)
    
    context = {
        # Existing context
        'tickets_count': tickets_count,
        'active_tickets': active_tickets,
        'customers_count': customers_count,
        'low_stock_items': low_stock_items,
        'overdue_count': overdue_count,
        'approaching_count': approaching_count,
        'ontrack_count': ontrack_count,
        'tickets': tickets,
        'recent_tickets': recent_tickets,
        
        # New context
        'new_tickets_today': new_tickets_today,
        'completed_today': completed_today,
        'notifications_count': notifications_count,
    }
    
    return render(request, 'dashboard.html', context)


# ===== Authentication Views =====

from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

def user_login(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            
            # Redirect to next URL if provided, otherwise dashboard
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'login.html')


@login_required
def user_logout(request):
    """User logout view."""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def tickets_list(request):
    """Display list of tickets with filters."""
    if not Ticket:
        return HttpResponseForbidden("Tickets app not available")
    
    tickets = Ticket.objects.select_related('customer').all()
    
    # Apply filters
    filter_type = request.GET.get('filter')
    status = request.GET.get('status')
    
    if filter_type == 'overdue':
        tickets = tickets.filter(
            deadline__lt=timezone.now(),
            status__in=['open', 'in_progress', 'pending']
        )
    elif filter_type == 'approaching':
        tickets = tickets.filter(
            deadline__gte=timezone.now(),
            deadline__lte=timezone.now() + timedelta(days=2),
            status__in=['open', 'in_progress', 'pending']
        )
    elif filter_type == 'ontrack':
        tickets = tickets.filter(
            deadline__gt=timezone.now() + timedelta(days=2),
            status__in=['open', 'in_progress', 'pending']
        )
    
    if status:
        tickets = tickets.filter(status=status)
    
    # Add color flags for display
    now = timezone.now()
    for ticket in tickets:
        if ticket.deadline:
            days_until = (ticket.deadline - now).days
            ticket.days_until_deadline = days_until
            
            if days_until < 0:
                ticket.color_flag = 'red'
            elif days_until == 0:
                ticket.color_flag = 'orange'
            elif days_until == 1:
                ticket.color_flag = 'yellow'
            else:
                ticket.color_flag = 'green'
        else:
            ticket.days_until_deadline = None
            ticket.color_flag = 'blue'
    
    context = {
        'tickets': tickets,
        'filter_type': filter_type,
        'status': status,
    }
    
    return render(request, 'tickets_list.html', context)


# ===== Document Views =====

class DocumentListView(LoginRequiredMixin, ListView):
    """Display list of uploaded documents."""
    model = DocumentUpload
    template_name = 'documents/document_list.html'
    context_object_name = 'documents'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = DocumentUpload.objects.all()
        doc_type = self.request.GET.get('type')
        if doc_type:
            queryset = queryset.filter(document_type=doc_type)
        return queryset


class DocumentUploadView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """Upload new documents."""
    model = DocumentUpload
    form_class = DocumentUploadForm
    template_name = 'documents/document_upload.html'
    success_url = '/documents/'
    
    def test_func(self):
        """Only allow managers and staff with upload permission."""
        return self.request.user.groups.filter(name__in=['Manager', 'Staff', 'Admin']).exists()
    
    def form_valid(self, form):
        form.instance.uploaded_by = self.request.user
        return super().form_valid(form)


@login_required
def download_document(request, pk):
    """Download a document."""
    document = get_object_or_404(DocumentUpload, pk=pk)
    
    response = FileResponse(document.file.open('rb'), as_attachment=True)
    response['Content-Disposition'] = f'attachment; filename="{document.file.name}"'
    return response


# ===== Export & Report Views =====

@login_required
def export_tickets_to_excel(request):
    """Export all tickets to Excel spreadsheet."""
    if not request.user.groups.filter(name__in=['Manager', 'Admin']).exists():
        return HttpResponseForbidden()
    
    if not Ticket:
        return HttpResponseForbidden("Tickets app not available")
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tickets"
    
    # Headers
    headers = ['ID', 'Customer', 'Technician', 'Status', 'Priority', 'Deadline', 'Days Left', 'Flagged']
    ws.append(headers)
    
    # Style header
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
    
    # Add data
    tickets = Ticket.objects.select_related('customer').all()
    now = timezone.now()
    
    for ticket in tickets:
        days_left = (ticket.deadline - now).days if getattr(ticket, 'deadline', None) else "N/A"
        ws.append([
            ticket.id,
            str(getattr(ticket, 'customer', 'N/A')),
            str(getattr(ticket, 'technician', 'Unassigned')) if getattr(ticket, 'technician', None) else "Unassigned",
            getattr(ticket, 'status', 'N/A'),
            getattr(ticket, 'priority', 'N/A'),
            ticket.deadline.strftime('%Y-%m-%d') if getattr(ticket, 'deadline', None) else "",
            days_left,
            "Yes" if getattr(ticket, 'is_flagged', False) else "No"
        ])
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        ws.column_dimensions[column_letter].width = max_length + 2
    
    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    response = FileResponse(output, as_attachment=True, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="tickets_export.xlsx"'
    return response


@login_required
def export_tickets_to_pdf(request):
    """Export all tickets to PDF report."""
    if not request.user.groups.filter(name__in=['Manager', 'Admin']).exists():
        return HttpResponseForbidden()
    
    if not Ticket:
        return HttpResponseForbidden("Tickets app not available")
    
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter, title="Tickets Report")
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#4472C4'),
        spaceAfter=30,
    )
    elements.append(Paragraph("Repair Shop - Tickets Report", title_style))
    elements.append(Paragraph(f"Generated: {timezone.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 0.5*inch))
    
    # Data
    tickets = Ticket.objects.select_related('customer').all()
    now = timezone.now()
    
    data = [['ID', 'Customer', 'Technician', 'Status', 'Priority', 'Deadline', 'Days Left']]
    
    for ticket in tickets:
        days_left = (ticket.deadline - now).days if getattr(ticket, 'deadline', None) else "N/A"
        data.append([
            str(ticket.id),
            str(getattr(ticket, 'customer', 'N/A')),
            str(getattr(ticket, 'technician', 'Unassigned')) if getattr(ticket, 'technician', None) else "Unassigned",
            getattr(ticket, 'status', 'N/A'),
            getattr(ticket, 'priority', 'N/A'),
            ticket.deadline.strftime('%Y-%m-%d') if getattr(ticket, 'deadline', None) else "",
            str(days_left),
        ])
    
    # Create table
    table = Table(data, colWidths=[0.6*inch, 1.2*inch, 1.2*inch, 1*inch, 0.8*inch, 0.9*inch, 0.8*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    elements.append(table)
    doc.build(elements)
    output.seek(0)
    
    response = FileResponse(output, as_attachment=True, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="tickets_report.pdf"'
    return response


@login_required
def generate_job_card(request, ticket_id):
    """Generate a job card PDF from a ticket."""
    if not Ticket:
        return HttpResponseForbidden("Tickets app not available")
    
    ticket = get_object_or_404(Ticket, pk=ticket_id)
    
    if not request.user.groups.filter(name__in=['Manager', 'Technician', 'Admin']).exists():
        return HttpResponseForbidden()
    
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter, title=f"Job Card {ticket.id}")
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=20, textColor=colors.HexColor('#4472C4'))
    
    # Header
    elements.append(Paragraph(f"JOB CARD #{ticket.id}", title_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Customer Info
    customer_data = [
        ['Customer:', str(getattr(ticket, 'customer', 'N/A'))],
        ['Date Created:', ticket.created_at.strftime('%Y-%m-%d') if getattr(ticket, 'created_at', None) else 'N/A'],
        ['Deadline:', ticket.deadline.strftime('%Y-%m-%d') if getattr(ticket, 'deadline', None) else 'N/A'],
        ['Status:', getattr(ticket, 'status', 'N/A').upper()],
        ['Priority:', getattr(ticket, 'priority', 'N/A').upper()],
        ['Technician:', str(getattr(ticket, 'technician', 'Unassigned'))],
    ]
    
    customer_table = Table(customer_data, colWidths=[1.5*inch, 3*inch])
    customer_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    
    elements.append(customer_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Description
    elements.append(Paragraph("<b>Description:</b>", styles['Heading3']))
    elements.append(Paragraph(str(getattr(ticket, 'description', 'No description provided')), styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Notes section
    elements.append(Paragraph("<b>Technician Notes:</b>", styles['Heading3']))
    elements.append(Paragraph("_" * 80, styles['Normal']))
    elements.append(Paragraph("_" * 80, styles['Normal']))
    elements.append(Paragraph("_" * 80, styles['Normal']))
    
    doc.build(elements)
    output.seek(0)
    
    response = FileResponse(output, as_attachment=True, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="jobcard_{ticket.id}.pdf"'
    return response


@login_required
def generate_ticket_pdf(request, ticket_id):
    """Generate a PDF containing all ticket information and return as download."""
    if not Ticket:
        return HttpResponseForbidden("Tickets app not available")
    
    ticket = get_object_or_404(Ticket, pk=ticket_id)
    
    # Permission check
    user = request.user
    allowed = user.groups.filter(name__in=['Manager', 'Admin']).exists()
    
    if not allowed:
        if hasattr(ticket, "created_by") and ticket.created_by == user:
            allowed = True
        if hasattr(ticket, "technician") and ticket.technician == user:
            allowed = True
    
    if not allowed:
        return HttpResponseForbidden("You don't have permission to download this ticket.")
    
    # Build PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    elements = []
    
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, alignment=1, textColor=colors.HexColor('#0b5ed7'))
    elements.append(Paragraph(f"Ticket #{ticket.id}", title_style))
    elements.append(Spacer(1, 0.15 * inch))
    
    # Basic info table
    info = [
        ['Customer', str(getattr(ticket, 'customer', 'N/A'))],
        ['Product', str(getattr(ticket, 'product', 'N/A'))],
        ['Serial', str(getattr(ticket, 'serial', 'N/A'))],
        ['Status', getattr(ticket, 'status', 'N/A')],
        ['Priority', getattr(ticket, 'priority', 'N/A')],
        ['Technician', str(getattr(ticket, 'technician', 'Unassigned'))],
        ['Created', ticket.created_at.strftime('%Y-%m-%d %H:%M') if getattr(ticket, 'created_at', None) else 'N/A'],
        ['Deadline', ticket.deadline.strftime('%Y-%m-%d') if getattr(ticket, 'deadline', None) else 'N/A'],
    ]
    table = Table(info, colWidths=[1.7 * inch, 4.8 * inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('INNERGRID', (0,0), (-1,-1), 0.25, colors.grey),
        ('BOX', (0,0), (-1,-1), 0.5, colors.black),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.2 * inch))
    
    # Description / notes
    elements.append(Paragraph("<b>Description</b>", styles['Heading3']))
    elements.append(Paragraph(str(getattr(ticket, 'description', 'No description provided')), styles['Normal']))
    elements.append(Spacer(1, 0.15 * inch))
    
    # Footer
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(f"Generated: {timezone.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    
    doc.build(elements)
    buffer.seek(0)
    
    filename = f"ticket_{ticket.id}.pdf"
    response = FileResponse(buffer, as_attachment=True, filename=filename, content_type='application/pdf')
    return response


@login_required
def ticket_detail(request, ticket_id):
    """Display ticket details with download and document links."""
    if not Ticket:
        return HttpResponseForbidden("Tickets app not available")
    
    ticket = get_object_or_404(Ticket, pk=ticket_id)
    
    # Permission check
    user = request.user
    allowed = user.groups.filter(name__in=['Manager', 'Admin']).exists()
    
    if not allowed:
        if hasattr(ticket, "created_by") and ticket.created_by == user:
            allowed = True
        if hasattr(ticket, "technician") and ticket.technician == user:
            allowed = True
    
    if not allowed:
        return HttpResponseForbidden("You don't have permission to view this ticket.")
    
    # Get related documents (optional - if you have a FK to Ticket)
    related_documents = DocumentUpload.objects.filter(
        description__icontains=str(ticket.id)
    ) if hasattr(DocumentUpload, 'description') else []
    
    context = {
        'ticket': ticket,
        'related_documents': related_documents,
    }
    
    return render(request, 'tickets/ticket_detail.html', context)