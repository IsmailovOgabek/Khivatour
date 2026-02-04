"""
Admin configuration for bookings app.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Booking, Payment, BookingNote


class PaymentInline(admin.TabularInline):
    """
    Inline admin for payments.
    """
    model = Payment
    extra = 0
    readonly_fields = ['transaction_id', 'amount', 'payment_method', 'status', 'created_at']
    can_delete = False


class BookingNoteInline(admin.TabularInline):
    """
    Inline admin for booking notes.
    """
    model = BookingNote
    extra = 1
    fields = ['note', 'is_internal', 'created_by', 'created_at']
    readonly_fields = ['created_at']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """
    Admin interface for Booking model.
    """
    list_display = [
        'booking_number', 'tour_title', 'user_email', 'booking_date',
        'number_of_persons', 'total_price', 'status_badge',
        'payment_status', 'created_at'
    ]
    list_filter = [
        'status', 'payment_status', 'booking_date', 'created_at'
    ]
    search_fields = [
        'booking_number', 'tour__title', 'user__email',
        'contact_name', 'contact_email', 'contact_phone'
    ]
    date_hierarchy = 'created_at'
    inlines = [PaymentInline, BookingNoteInline]
    readonly_fields = [
        'booking_number', 'created_at', 'updated_at',
        'cancelled_at', 'confirmation_sent_at'
    ]
    
    fieldsets = (
        (_('Booking Information'), {
            'fields': ('booking_number', 'user', 'tour', 'status', 'payment_status')
        }),
        (_('Booking Details'), {
            'fields': ('booking_date', 'number_of_persons')
        }),
        (_('Contact Information'), {
            'fields': ('contact_name', 'contact_email', 'contact_phone')
        }),
        (_('Pricing'), {
            'fields': ('price_per_person', 'discount_applied', 'total_price')
        }),
        (_('Special Requests'), {
            'fields': ('special_requests',),
            'classes': ('collapse',)
        }),
        (_('Cancellation'), {
            'fields': ('cancellation_reason', 'cancelled_at'),
            'classes': ('collapse',)
        }),
        (_('Confirmation'), {
            'fields': ('confirmation_sent', 'confirmation_sent_at'),
            'classes': ('collapse',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = [
        'confirm_bookings', 'complete_bookings', 
        'cancel_bookings', 'send_confirmation'
    ]
    
    def tour_title(self, obj):
        """
        Display tour title.
        """
        return obj.tour.title
    tour_title.short_description = _('Tour')
    
    def user_email(self, obj):
        """
        Display user email.
        """
        return obj.user.email
    user_email.short_description = _('User')
    
    def status_badge(self, obj):
        """
        Display status as colored badge.
        """
        colors = {
            'pending': 'warning',
            'confirmed': 'success',
            'cancelled': 'danger',
            'completed': 'info',
            'refunded': 'secondary',
        }
        color = colors.get(obj.status, 'secondary')
        return format_html(
            '<span class="badge bg-{}">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = _('Status')
    
    @admin.action(description=_('Confirm selected bookings'))
    def confirm_bookings(self, request, queryset):
        """
        Admin action to confirm bookings.
        """
        for booking in queryset:
            booking.confirm()
        self.message_user(
            request,
            _('Selected bookings have been confirmed.')
        )
    
    @admin.action(description=_('Complete selected bookings'))
    def complete_bookings(self, request, queryset):
        """
        Admin action to complete bookings.
        """
        queryset.update(status=Booking.Status.COMPLETED)
        self.message_user(
            request,
            _('Selected bookings have been marked as completed.')
        )
    
    @admin.action(description=_('Cancel selected bookings'))
    def cancel_bookings(self, request, queryset):
        """
        Admin action to cancel bookings.
        """
        for booking in queryset:
            booking.cancel()
        self.message_user(
            request,
            _('Selected bookings have been cancelled.')
        )
    
    @admin.action(description=_('Send confirmation emails'))
    def send_confirmation(self, request, queryset):
        """
        Admin action to send confirmation emails.
        """
        from django.core.mail import send_mail
        from django.conf import settings
        
        count = 0
        for booking in queryset:
            if not booking.confirmation_sent:
                try:
                    subject = f'Booking Confirmation - {booking.booking_number}'
                    message = f'''
                    Dear {booking.contact_name},

                    Your booking has been confirmed!

                    Booking Number: {booking.booking_number}
                    Tour: {booking.tour.title}
                    Date: {booking.booking_date}
                    Number of Persons: {booking.number_of_persons}
                    Total Price: ${booking.total_price}

                    Thank you for choosing us!
                    '''
                    send_mail(
                        subject=subject,
                        message=message,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[booking.contact_email],
                        fail_silently=True,
                    )
                    booking.confirmation_sent = True
                    booking.confirmation_sent_at = timezone.now()
                    booking.save()
                    count += 1
                except Exception as e:
                    self.message_user(
                        request,
                        _('Error sending email for %(booking)s: %(error)s') % {
                            'booking': booking.booking_number,
                            'error': str(e)
                        },
                        level='error'
                    )
        
        if count > 0:
            self.message_user(
                request,
                _('Confirmation emails sent for %(count)s bookings.') % {'count': count}
            )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """
    Admin interface for Payment model.
    """
    list_display = [
        'transaction_id', 'booking_number', 'amount',
        'payment_method', 'status', 'created_at'
    ]
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['transaction_id', 'booking__booking_number']
    readonly_fields = ['created_at', 'updated_at']
    
    def booking_number(self, obj):
        """
        Display booking number.
        """
        return obj.booking.booking_number
    booking_number.short_description = _('Booking')


@admin.register(BookingNote)
class BookingNoteAdmin(admin.ModelAdmin):
    """
    Admin interface for BookingNote model.
    """
    list_display = ['booking', 'note_preview', 'is_internal', 'created_at']
    list_filter = ['is_internal', 'created_at']
    search_fields = ['booking__booking_number', 'note']
    
    def note_preview(self, obj):
        """
        Display truncated note.
        """
        return obj.note[:100] + '...' if len(obj.note) > 100 else obj.note
    note_preview.short_description = _('Note')
