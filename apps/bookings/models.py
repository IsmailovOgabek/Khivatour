"""
Models for bookings app.
"""
import uuid
from datetime import date, timedelta

from django.db import models
from django.urls import reverse
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.tours.models import Tour


class Booking(models.Model):
    """
    Model for tour bookings/reservations.
    """
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        CONFIRMED = 'confirmed', _('Confirmed')
        CANCELLED = 'cancelled', _('Cancelled')
        COMPLETED = 'completed', _('Completed')
        REFUNDED = 'refunded', _('Refunded')

    class PaymentStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PAID = 'paid', _('Paid')
        FAILED = 'failed', _('Failed')
        REFUNDED = 'refunded', _('Refunded')

    # Booking identification
    booking_number = models.CharField(
        _('booking number'),
        max_length=20,
        unique=True,
        editable=False,
        help_text=_('Unique booking reference number.')
    )

    # Relationships
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name=_('user')
    )
    tour = models.ForeignKey(
        Tour,
        on_delete=models.PROTECT,
        related_name='bookings',
        verbose_name=_('tour')
    )

    # Booking details
    booking_date = models.DateField(
        _('booking date'),
        help_text=_('The date when the tour will take place.')
    )
    number_of_persons = models.PositiveIntegerField(
        _('number of persons'),
        default=1,
        validators=[MinValueValidator(1)],
        help_text=_('Number of people for this booking.')
    )

    # Contact information
    contact_name = models.CharField(
        _('contact name'),
        max_length=200,
        help_text=_('Primary contact person name.')
    )
    contact_email = models.EmailField(
        _('contact email'),
        help_text=_('Email for booking confirmation.')
    )
    contact_phone = models.CharField(
        _('contact phone'),
        max_length=20,
        help_text=_('Phone number for contact.')
    )

    # Special requests
    special_requests = models.TextField(
        _('special requests'),
        blank=True,
        help_text=_('Any special requests or requirements.')
    )

    # Pricing
    price_per_person = models.DecimalField(
        _('price per person'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Price per person at time of booking.')
    )
    total_price = models.DecimalField(
        _('total price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Total price for the booking.')
    )
    discount_applied = models.DecimalField(
        _('discount applied'),
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Discount amount applied to this booking.')
    )

    # Status
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        help_text=_('Current status of the booking.')
    )
    payment_status = models.CharField(
        _('payment status'),
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        help_text=_('Payment status of the booking.')
    )

    # Cancellation
    cancellation_reason = models.TextField(
        _('cancellation reason'),
        blank=True,
        help_text=_('Reason for cancellation (if applicable).')
    )
    cancelled_at = models.DateTimeField(
        _('cancelled at'),
        blank=True,
        null=True,
        help_text=_('When the booking was cancelled.')
    )

    # Confirmation
    confirmation_sent = models.BooleanField(
        _('confirmation sent'),
        default=False,
        help_text=_('Whether confirmation email has been sent.')
    )
    confirmation_sent_at = models.DateTimeField(
        _('confirmation sent at'),
        blank=True,
        null=True
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('booking')
        verbose_name_plural = _('bookings')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['booking_number']),
            models.Index(fields=['status']),
            models.Index(fields=['payment_status']),
            models.Index(fields=['booking_date']),
            models.Index(fields=['created_at']),
            models.Index(fields=['user', 'status']),
        ]

    def __str__(self):
        return f"{self.booking_number} - {self.tour.title} ({self.user.email})"

    def save(self, *args, **kwargs):
        """
        Auto-generate booking number if not provided.
        Calculate total price.
        """
        if not self.booking_number:
            self.booking_number = self.generate_booking_number()
        
        # Calculate total price
        self.total_price = (
            self.price_per_person * self.number_of_persons
        ) - self.discount_applied
        
        super().save(*args, **kwargs)

    def generate_booking_number(self):
        """
        Generate a unique booking number.
        Format: GYG-YYYYMMDD-XXXXX
        """
        from datetime import datetime
        date_str = datetime.now().strftime('%Y%m%d')
        unique_id = str(uuid.uuid4().int)[:5].upper()
        return f"GYG-{date_str}-{unique_id}"

    def get_absolute_url(self):
        return reverse('bookings:booking_detail', kwargs={'booking_number': self.booking_number})

    @property
    def is_upcoming(self):
        """
        Check if the booking is upcoming (not completed or cancelled).
        """
        return self.status in [self.Status.PENDING, self.Status.CONFIRMED]

    @property
    def is_past(self):
        """
        Check if the booking date has passed.
        """
        return self.booking_date < date.today()

    @property
    def can_be_cancelled(self):
        """
        Check if the booking can be cancelled.
        Bookings can be cancelled if:
        - Status is pending or confirmed
        - Booking date is at least 24 hours in the future
        """
        if self.status not in [self.Status.PENDING, self.Status.CONFIRMED]:
            return False
        
        # Can cancel if booking is more than 24 hours away
        min_cancel_date = date.today() + timedelta(days=1)
        return self.booking_date >= min_cancel_date

    @property
    def can_be_modified(self):
        """
        Check if the booking can be modified.
        """
        return self.can_be_cancelled

    def confirm(self):
        """
        Confirm the booking.
        """
        self.status = self.Status.CONFIRMED
        self.save(update_fields=['status', 'updated_at'])

    def cancel(self, reason=''):
        """
        Cancel the booking.
        """
        from django.utils import timezone
        self.status = self.Status.CANCELLED
        self.cancellation_reason = reason
        self.cancelled_at = timezone.now()
        self.save(update_fields=['status', 'cancellation_reason', 'cancelled_at'])

    def complete(self):
        """
        Mark the booking as completed.
        """
        self.status = self.Status.COMPLETED
        self.save(update_fields=['status', 'updated_at'])


class Payment(models.Model):
    """
    Model for recording payment transactions.
    """
    class PaymentMethod(models.TextChoices):
        CREDIT_CARD = 'credit_card', _('Credit Card')
        DEBIT_CARD = 'debit_card', _('Debit Card')
        PAYPAL = 'paypal', _('PayPal')
        BANK_TRANSFER = 'bank_transfer', _('Bank Transfer')
        CASH = 'cash', _('Cash')

    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
        REFUNDED = 'refunded', _('Refunded')

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name=_('booking')
    )
    transaction_id = models.CharField(
        _('transaction ID'),
        max_length=100,
        unique=True,
        help_text=_('Payment gateway transaction ID.')
    )
    amount = models.DecimalField(
        _('amount'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    currency = models.CharField(
        _('currency'),
        max_length=3,
        default='USD'
    )
    payment_method = models.CharField(
        _('payment method'),
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CREDIT_CARD
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    payment_data = models.JSONField(
        _('payment data'),
        blank=True,
        null=True,
        help_text=_('Additional payment gateway response data.')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('payment')
        verbose_name_plural = _('payments')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transaction_id} - {self.amount} {self.currency}"


class BookingNote(models.Model):
    """
    Model for internal notes on bookings.
    """
    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='notes',
        verbose_name=_('booking')
    )
    note = models.TextField(_('note'))
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('created by')
    )
    is_internal = models.BooleanField(
        _('internal'),
        default=True,
        help_text=_('Internal notes are not visible to customers.')
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('booking note')
        verbose_name_plural = _('booking notes')
        ordering = ['-created_at']

    def __str__(self):
        return f"Note on {self.booking.booking_number}"
