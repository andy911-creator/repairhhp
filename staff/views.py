from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.db.models import Q, Count
from django.contrib import messages

from .models import StaffMember
from .forms import StaffMemberForm


class StaffListView(ListView):
    """Display list of all staff members."""
    model = StaffMember
    template_name = 'staff/staff_list.html'
    context_object_name = 'staff_members'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = StaffMember.objects.filter(is_active=True)
        
        # Search functionality
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(title__icontains=search_query)
            )
        
        # Department filter
        department = self.request.GET.get('department')
        if department:
            queryset = queryset.filter(department=department)
        
        return queryset.select_related('user')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['departments'] = StaffMember.DEPARTMENT_CHOICES
        context['selected_department'] = self.request.GET.get('department', '')
        context['search_query'] = self.request.GET.get('search', '')
        
        # Department statistics
        context['department_stats'] = StaffMember.objects.filter(
            is_active=True
        ).values('department').annotate(
            count=Count('id')
        )
        
        return context


class StaffDetailView(DetailView):
    """Display detailed information about a staff member."""
    model = StaffMember
    template_name = 'staff/staff_detail.html'
    context_object_name = 'staff_member'
    
    def get_queryset(self):
        return StaffMember.objects.select_related('user')


class StaffCreateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, CreateView):
    """Create a new staff member."""
    model = StaffMember
    form_class = StaffMemberForm
    template_name = 'staff/staff_form.html'
    success_message = "Staff member %(first_name)s %(last_name)s was created successfully."
    permission_required = 'staff.add_staffmember'
    
    def get_success_url(self):
        return reverse_lazy('staff:detail', kwargs={'pk': self.object.pk})


class StaffUpdateView(LoginRequiredMixin, PermissionRequiredMixin, SuccessMessageMixin, UpdateView):
    """Update an existing staff member."""
    model = StaffMember
    form_class = StaffMemberForm
    template_name = 'staff/staff_form.html'
    success_message = "Staff member %(first_name)s %(last_name)s was updated successfully."
    permission_required = 'staff.change_staffmember'
    
    def get_success_url(self):
        return reverse_lazy('staff:detail', kwargs={'pk': self.object.pk})


class StaffDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Delete a staff member (soft delete by setting is_active=False)."""
    model = StaffMember
    template_name = 'staff/staff_confirm_delete.html'
    success_url = reverse_lazy('staff:list')
    permission_required = 'staff.delete_staffmember'
    
    def delete(self, request, *args, **kwargs):
        """Soft delete: set is_active to False instead of deleting."""
        self.object = self.get_object()
        success_url = self.get_success_url()
        self.object.is_active = False
        self.object.save()
        messages.success(request, f"Staff member {self.object.get_full_name()} has been deactivated.")
        return redirect(success_url)


def staff_by_department(request, department):
    """Display staff members filtered by department."""
    staff_members = StaffMember.objects.filter(
        department=department,
        is_active=True
    ).select_related('user')
    
    department_display = dict(StaffMember.DEPARTMENT_CHOICES).get(department, department)
    
    context = {
        'staff_members': staff_members,
        'department': department,
        'department_display': department_display,
    }
    
    return render(request, 'staff/staff_by_department.html', context)


def staff_directory(request):
    """Display staff directory with all departments."""
    departments = []
    
    for dept_code, dept_name in StaffMember.DEPARTMENT_CHOICES:
        staff = StaffMember.objects.filter(
            department=dept_code,
            is_active=True
        ).select_related('user')
        
        if staff.exists():
            departments.append({
                'code': dept_code,
                'name': dept_name,
                'staff': staff,
                'count': staff.count()
            })
    
    context = {
        'departments': departments,
        'total_staff': StaffMember.objects.filter(is_active=True).count()
    }
    
    return render(request, 'staff/staff_directory.html', context)