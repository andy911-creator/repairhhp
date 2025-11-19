from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from datetime import datetime


class MockCustomer:
    def __init__(self, first_name, last_name):
        self.first_name = first_name
        self.last_name = last_name
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"


class MockTechnician:
    def __init__(self, name):
        self.name = name
    
    def get_full_name(self):
        return self.name


class MockTicket:
    def __init__(self, ticket_id, ticket_number, customer, technician, color_flag, is_flagged, status, deadline, days_until, device_type, created_at, priority='Medium'):
        self.id = ticket_id
        self.ticket_number = ticket_number
        self.customer = customer
        self.technician = technician
        self.color_flag = color_flag
        self.is_flagged = is_flagged
        self.status = status
        self.deadline = deadline
        self.days_until_deadline = days_until
        self.device_type = device_type
        self.created_at = created_at
        self.priority = priority
    
    def get_status_display(self):
        return self.status
    
    def get_priority_display(self):
        return self.priority


def user_login(request):
    """Handle user login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'registration/login.html', {
                'error': 'Invalid username or password'
            })
    
    # If user is already authenticated, redirect to dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    return render(request, 'registration/login.html')


@login_required
def logout_view(request):
    """Handle user logout"""
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    customer1 = MockCustomer('John', 'Doe')
    customer2 = MockCustomer('Jane', 'Smith')
    customer3 = MockCustomer('Bob', 'Wilson')
    customer4 = MockCustomer('Alice', 'Johnson')
    customer5 = MockCustomer('Charlie', 'Brown')
    
    tech1 = MockTechnician('Mike Smith')
    tech2 = MockTechnician('Sarah Johnson')
    
    context = {
        'tickets_count': 42,
        'active_tickets': 15,
        'customers_count': 128,
        'low_stock_items': 3,
        'overdue_count': 5,
        'approaching_count': 8,
        'ontrack_count': 12,
        'notifications_count': 13,
        'tickets': [
            MockTicket(1, 'TKT-001', customer1, tech1, 'red', True, 'In Progress', '2025-11-20 14:00', 2, 'iPhone 13 Pro', '2025-11-10', 'High'),
            MockTicket(2, 'TKT-002', customer2, tech2, 'yellow', False, 'Pending Parts', '2025-11-25 10:00', 7, 'Samsung Galaxy S21', '2025-11-12', 'Medium'),
            MockTicket(3, 'TKT-003', customer3, None, 'green', False, 'New', '2025-12-01 16:00', 13, 'iPad Air', '2025-11-15', 'Low'),
            MockTicket(4, 'TKT-004', customer4, tech1, 'orange', True, 'Awaiting Approval', '2025-11-22 09:00', 4, 'MacBook Pro', '2025-11-14', 'High'),
            MockTicket(5, 'TKT-005', customer5, tech2, 'green', False, 'In Progress', '2025-11-28 15:00', 10, 'Google Pixel 7', '2025-11-16', 'Medium'),
        ],
        'recent_tickets': [
            MockTicket(1, 'TKT-001', customer1, tech1, 'red', True, 'In Progress', '2025-11-20 14:00', 2, 'iPhone 13 Pro', '2025-11-10', 'High'),
            MockTicket(2, 'TKT-002', customer2, tech2, 'yellow', False, 'Pending Parts', '2025-11-25 10:00', 7, 'Samsung Galaxy S21', '2025-11-12', 'Medium'),
            MockTicket(3, 'TKT-003', customer3, None, 'green', False, 'New', '2025-12-01 16:00', 13, 'iPad Air', '2025-11-15', 'Low'),
            MockTicket(4, 'TKT-004', customer4, tech1, 'orange', True, 'Awaiting Approval', '2025-11-22 09:00', 4, 'MacBook Pro', '2025-11-14', 'High'),
            MockTicket(5, 'TKT-005', customer5, tech2, 'green', False, 'In Progress', '2025-11-28 15:00', 10, 'Google Pixel 7', '2025-11-16', 'Medium'),
        ]
    }
    return render(request, 'dashboard.html', context)


@login_required
def tickets_list_view(request):
    return HttpResponse('<h1>Tickets List</h1><p>This is a placeholder for the tickets list page.</p><a href="/">Back to Dashboard</a>')


@login_required
def ticket_detail_view(request, pk):
    return HttpResponse(f'<h1>Ticket Detail #{pk}</h1><p>This is a placeholder for ticket detail page.</p><a href="/">Back to Dashboard</a>')


@login_required
def technicians_list_view(request):
    return HttpResponse('<h1>Technicians</h1><p>This is a placeholder for the technicians page.</p><a href="/">Back to Dashboard</a>')


@login_required
def staff_list_view(request):
    return HttpResponse('<h1>Staff</h1><p>This is a placeholder for the staff page.</p><a href="/">Back to Dashboard</a>')


@login_required
def document_list_view(request):
    return HttpResponse('<h1>Documents</h1><p>This is a placeholder for the documents page.</p><a href="/">Back to Dashboard</a>')


@login_required
def document_upload_view(request):
    return HttpResponse('<h1>Upload Document</h1><p>This is a placeholder for the document upload page.</p><a href="/">Back to Dashboard</a>')


@login_required
def export_excel_view(request):
    return HttpResponse('<h1>Export to Excel</h1><p>Excel export functionality would be implemented here.</p><a href="/">Back to Dashboard</a>')


@login_required
def export_pdf_view(request):
    return HttpResponse('<h1>Export to PDF</h1><p>PDF export functionality would be implemented here.</p><a href="/">Back to Dashboard</a>')