from django.shortcuts import render, get_object_or_404
from .models import Ticket
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.utils import timezone

def ticket_list(request):
    tickets = Ticket.objects.all()
    return render(request, 'tickets/ticket_list.html', {'tickets': tickets})

def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    return render(request, 'tickets/ticket_detail.html', {'ticket': ticket})

@require_POST
def check_ticket_deadlines(request):
    now = timezone.now()
    qs = Ticket.objects.filter(deadline__lt=now).exclude(status__in=['resolved','completed'])
    flagged = 0
    for t in qs:
        if not t.is_flagged:
            t.is_flagged = True
            t.status = 'overdue'
            t.flagged_date = now
            t.save(update_fields=['is_flagged','status','flagged_date','color_flag'])
            flagged += 1
    return JsonResponse({'success': True, 'flagged_count': flagged, 'total_overdue': qs.count()})

@require_POST
def start_ticket_work(request, ticket_id):
    t = get_object_or_404(Ticket, pk=ticket_id)
    t.status = 'in_progress'
    t.started_at = timezone.now()
    t.save(update_fields=['status','started_at','color_flag'])
    return JsonResponse({'success': True, 'status': t.status, 'color_flag': t.color_flag})

@require_POST
def complete_ticket(request, ticket_id):
    t = get_object_or_404(Ticket, pk=ticket_id)
    t.status = 'completed'
    t.completion_date = timezone.now()
    t.save()
    return JsonResponse({'success': True, 'status': t.status, 'color_flag': t.color_flag, 'days_taken': t.days_taken})
