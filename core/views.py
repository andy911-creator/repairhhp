from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.db.models import F
from tickets.models import Ticket
from customers.models import Customer
from inventory.models import InventoryItem
from invoices.models import Invoice


@login_required
def dashboard(request):
    tickets_count = Ticket.objects.count()
    customers_count = Customer.objects.count()
    active_tickets = Ticket.objects.exclude(status__in=['delivered', 'closed']).count()
    low_stock_items = InventoryItem.objects.filter(quantity_in_stock__lte=F('reorder_threshold')).count()
    
    recent_tickets = Ticket.objects.select_related('customer', 'assigned_to').order_by('-created_at')[:10]
    
    context = {
        'tickets_count': tickets_count,
        'customers_count': customers_count,
        'active_tickets': active_tickets,
        'low_stock_items': low_stock_items,
        'recent_tickets': recent_tickets,
    }
    return render(request, 'dashboard.html', context)


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    return redirect('login')
