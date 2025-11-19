from django.shortcuts import render
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

# Import your models
from tickets.models import Ticket
from customers.models import Customer
from staff.models import StaffMember


@login_required
def global_search(request):
    """
    Global search across customers, tickets, and staff members.
    """
    query = request.GET.get('q', '').strip()
    search_type = request.GET.get('type', 'all')  # all, customers, tickets, staff
    
    results = {
        'customers': [],
        'tickets': [],
        'staff': [],
        'query': query,
        'search_type': search_type,
        'total_results': 0
    }
    
    if query:
        # Search Customers (removed .select_related('user'))
        if search_type in ['all', 'customers']:
            customers = Customer.objects.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(email__icontains=query) |
                Q(phone__icontains=query) |
                Q(address__icontains=query)
            )[:20]
            results['customers'] = customers
        
        # Search Tickets
        if search_type in ['all', 'tickets']:
            tickets = Ticket.objects.filter(
                Q(ticket_number__icontains=query) |
                Q(problem_description__icontains=query) |
                Q(diagnosis__icontains=query) |
                Q(customer__first_name__icontains=query) |
                Q(customer__last_name__icontains=query) |
                Q(customer__phone__icontains=query) |
                Q(customer__email__icontains=query) |
                Q(assigned_to__first_name__icontains=query) |
                Q(assigned_to__last_name__icontains=query) |
                Q(device_model__icontains=query) |
                Q(device_brand__icontains=query) |
                Q(serial_number__icontains=query)
            ).select_related('customer', 'assigned_to').distinct()[:20]
            results['tickets'] = tickets
        
        # Search Staff
        if search_type in ['all', 'staff']:
            staff = StaffMember.objects.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(email__icontains=query) |
                Q(phone__icontains=query) |
                Q(title__icontains=query)
            ).filter(is_active=True)[:20]
            results['staff'] = staff
        
        # Calculate total results
        results['total_results'] = (
            len(results['customers']) + 
            len(results['tickets']) + 
            len(results['staff'])
        )
    
    return render(request, 'search/search_results.html', results)


@login_required
def quick_search(request):
    """
    Quick search API for autocomplete/suggestions.
    Returns JSON data for AJAX requests.
    """
    query = request.GET.get('q', '').strip()
    results = []
    
    if query and len(query) >= 2:  # Minimum 2 characters
        # Search Customers
        customers = Customer.objects.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(phone__icontains=query) |
            Q(email__icontains=query)
        )[:5]
        
        for customer in customers:
            results.append({
                'type': 'customer',
                'id': customer.id,
                'title': customer.get_full_name(),
                'subtitle': f"{customer.phone or customer.email}",
                'url': f'/customers/{customer.id}/',
                'icon': 'person'
            })
        
        # Search Tickets
        tickets = Ticket.objects.filter(
            Q(ticket_number__icontains=query) |
            Q(problem_description__icontains=query) |
            Q(customer__first_name__icontains=query) |
            Q(customer__last_name__icontains=query) |
            Q(customer__phone__icontains=query)
        ).select_related('customer')[:5]
        
        for ticket in tickets:
            results.append({
                'type': 'ticket',
                'id': ticket.id,
                'title': f"#{ticket.ticket_number}",
                'subtitle': f"Customer: {ticket.customer.get_full_name() if ticket.customer else 'N/A'}",
                'url': f'/tickets/{ticket.id}/',
                'icon': 'ticket',
                'status': ticket.status
            })
        
        # Search Staff
        staff = StaffMember.objects.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        ).filter(is_active=True)[:5]
        
        for member in staff:
            results.append({
                'type': 'staff',
                'id': member.id,
                'title': member.get_full_name(),
                'subtitle': f"{member.title or 'Staff'} - {member.get_department_display()}",
                'url': member.get_absolute_url(),
                'icon': 'person-badge'
            })
    
    return JsonResponse({
        'results': results,
        'count': len(results)
    })