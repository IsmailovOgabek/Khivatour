"""
Forms for bookings app.
"""
from datetime import date, timedelta

from django import forms
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _

from .models import Booking


class BookingCreateForm(forms.ModelForm):
    """
    Form for creating a new booking.
    """
    booking_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'min': (date.today() + timedelta(days=1)).isoformat()
        }),
        label=_('Tour Date'),
        help_text=_('Select the date for your tour.')
    )
    number_of_persons = forms.IntegerField(
        min_value=1,
        max_value=50,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1',
            'max': '50'
        }),
        label=_('Number of Persons'),
        help_text=_('How many people will be attending?')
    )
    contact_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('Full Name')
        }),
        label=_('Contact Name')
    )
    contact_email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': _('email@example.com')
        }),
        label=_('Contact Email')
    )
    contact_phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('+1 234 567 8900')
        }),
        label=_('Contact Phone')
    )
    special_requests = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': _('Any special requests or requirements...')
        }),
        label=_('Special Requests'),
        help_text=_('Optional: Dietary requirements, accessibility needs, etc.')
    )
    terms_accepted = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label=_('I agree to the booking terms and conditions')
    )

    class Meta:
        model = Booking
        fields = [
            'booking_date', 'number_of_persons',
            'contact_name', 'contact_email', 'contact_phone',
            'special_requests'
        ]

    def __init__(self, *args, **kwargs):
        """
        Initialize form with user data.
        """
        self.user = kwargs.pop('user', None)
        self.tour = kwargs.pop('tour', None)
        super().__init__(*args, **kwargs)
        
        # Pre-fill user data if available
        if self.user:
            self.fields['contact_name'].initial = self.user.get_full_name()
            self.fields['contact_email'].initial = self.user.email
            self.fields['contact_phone'].initial = self.user.phone_number or ''

    def clean_booking_date(self):
        """
        Validate that booking date is in the future.
        """
        booking_date = self.cleaned_data.get('booking_date')
        min_date = date.today() + timedelta(days=1)
        
        if booking_date < min_date:
            raise forms.ValidationError(
                _('Booking date must be at least 1 day in the future.')
            )
        
        return booking_date

    def clean_number_of_persons(self):
        """
        Validate number of persons doesn't exceed tour capacity.
        """
        number_of_persons = self.cleaned_data.get('number_of_persons')
        
        if self.tour and number_of_persons > self.tour.max_participants:
            raise forms.ValidationError(
                _('This tour allows a maximum of %(max)s participants.') % {
                    'max': self.tour.max_participants
                }
            )
        
        return number_of_persons

    def save(self, commit=True):
        """
        Save the booking with tour price.
        """
        booking = super().save(commit=False)
        
        if self.user:
            booking.user = self.user
        if self.tour:
            booking.tour = self.tour
            booking.price_per_person = self.tour.price
        
        if commit:
            booking.save()
        
        return booking


class BookingUpdateForm(forms.ModelForm):
    """
    Form for updating an existing booking.
    """
    booking_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        label=_('Tour Date')
    )
    number_of_persons = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1'
        }),
        label=_('Number of Persons')
    )
    contact_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Contact Name')
    )
    contact_email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
        label=_('Contact Email')
    )
    contact_phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label=_('Contact Phone')
    )
    special_requests = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3
        }),
        label=_('Special Requests')
    )

    class Meta:
        model = Booking
        fields = [
            'booking_date', 'number_of_persons',
            'contact_name', 'contact_email', 'contact_phone',
            'special_requests'
        ]

    def clean_booking_date(self):
        """
        Validate that booking date is in the future.
        """
        booking_date = self.cleaned_data.get('booking_date')
        min_date = date.today() + timedelta(days=1)
        
        if booking_date < min_date:
            raise forms.ValidationError(
                _('Booking date must be at least 1 day in the future.')
            )
        
        return booking_date


class BookingCancelForm(forms.Form):
    """
    Form for cancelling a booking.
    """
    cancellation_reason = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': _('Please tell us why you are cancelling...')
        }),
        label=_('Cancellation Reason'),
        help_text=_('Optional: Your feedback helps us improve.')
    )
    confirm_cancellation = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label=_('I confirm that I want to cancel this booking')
    )


class BookingFilterForm(forms.Form):
    """
    Form for filtering bookings in the user's booking history.
    """
    STATUS_CHOICES = [
        ('', _('All Statuses')),
        ('upcoming', _('Upcoming')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]
    
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select',
            'onchange': 'this.form.submit()'
        }),
        label=_('Filter by Status')
    )
