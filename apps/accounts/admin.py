"""
Admin configuration for accounts app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom admin interface for User model.
    """
    list_display = [
        'email', 'username', 'first_name', 'last_name', 
        'phone_number', 'is_verified', 'is_staff', 
        'date_joined', 'total_bookings'
    ]
    list_filter = [
        'is_staff', 'is_superuser', 'is_active', 
        'is_verified', 'newsletter_subscribed', 'date_joined'
    ]
    search_fields = [
        'email', 'username', 'first_name', 
        'last_name', 'phone_number'
    ]
    ordering = ['-date_joined']
    date_hierarchy = 'date_joined'
    
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        (_('Personal Info'), {
            'fields': ('first_name', 'last_name', 'phone_number', 'avatar', 'bio')
        }),
        (_('Location'), {
            'fields': ('country', 'city'),
            'classes': ('collapse',)
        }),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Status'), {
            'fields': ('is_verified', 'newsletter_subscribed'),
        }),
        (_('Important dates'), {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'first_name', 'last_name', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['last_login', 'date_joined']
    
    def total_bookings(self, obj):
        """
        Display total number of bookings for the user.
        """
        return obj.total_bookings
    total_bookings.short_description = _('Bookings')
    
    def get_queryset(self, request):
        """
        Optimize queryset with select_related and prefetch_related.
        """
        return super().get_queryset(request).prefetch_related('bookings', 'reviews')
