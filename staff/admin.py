from django.contrib import admin
from django.utils.html import format_html
from .models import StaffMember


@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    """Admin configuration for StaffMember model."""
    
    list_display = [
        'photo_thumbnail',
        'first_name',
        'last_name',
        'department',
        'title',
        'email',
        'is_active',
        'created_at',
    ]
    
    list_filter = [
        'department',
        'is_active',
        'created_at',
        'hire_date',
    ]
    
    search_fields = [
        'first_name',
        'last_name',
        'email',
        'title',
        'user__username',
    ]
    
    readonly_fields = [
        'created_at',
        'updated_at',
        'photo_preview',
    ]
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('user', 'first_name', 'last_name', 'email', 'phone')
        }),
        ('Professional Information', {
            'fields': ('department', 'title', 'hire_date')
        }),
        ('Media', {
            'fields': ('photo', 'photo_preview', 'bio')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    list_per_page = 25
    date_hierarchy = 'created_at'
    
    actions = ['activate_members', 'deactivate_members']
    
    def photo_thumbnail(self, obj):
        """Display small thumbnail in list view."""
        if obj.photo:
            return format_html(
                '<img src="{}" width="50" height="50" style="border-radius: 50%; object-fit: cover;" />',
                obj.photo.url
            )
        return format_html('<div style="width: 50px; height: 50px; background: #ddd; border-radius: 50%;"></div>')
    photo_thumbnail.short_description = 'Photo'
    
    def photo_preview(self, obj):
        """Display larger photo preview in detail view."""
        if obj.photo:
            return format_html(
                '<img src="{}" width="200" style="border-radius: 8px;" />',
                obj.photo.url
            )
        return "No photo uploaded"
    photo_preview.short_description = 'Photo Preview'
    
    @admin.action(description='Activate selected staff members')
    def activate_members(self, request, queryset):
        """Bulk activate staff members."""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} staff member(s) activated.')
    
    @admin.action(description='Deactivate selected staff members')
    def deactivate_members(self, request, queryset):
        """Bulk deactivate staff members."""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} staff member(s) deactivated.')
    
    def get_queryset(self, request):
        """Optimize queries with select_related."""
        qs = super().get_queryset(request)
        return qs.select_related('user')