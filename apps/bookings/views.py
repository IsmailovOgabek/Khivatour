"""
Views for bookings app.
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, 
    DetailView, 
    CreateView,
    UpdateView,
    FormView,
)
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

from apps.tours.models import Tour
from .models import Booking
from .forms import (
    BookingCreateForm, 
    BookingUpdateForm, 
    BookingCancelForm,
    BookingFilterForm
)


class BookingListView(LoginRequiredMixin, ListView):
    """
    List view for user's bookings.
    """
    model = Booking
    template_name = 'bookings/booking_list.html'
    context_object_name = 'bookings'
    paginate_by = 10

    def get_queryset(self):
        """
        Filter bookings by current user and status filter.
        """
        queryset = Booking.objects.filter(
            user=self.request.user
        ).select_related('tour').order_by('-created_at')
        
        # Apply status filter
        status_filter = self.request.GET.get('status')
        if status_filter == 'upcoming':
            queryset = queryset.filter(
                status__in=[Booking.Status.PENDING, Booking.Status.CONFIRMED]
            )
        elif status_filter == 'completed':
            queryset = queryset.filter(status=Booking.Status.COMPLETED)
        elif status_filter == 'cancelled':
            queryset = queryset.filter(status=Booking.Status.CANCELLED)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = _('My Bookings')
        context['meta_description'] = _('View and manage your tour bookings.')
        context['filter_form'] = BookingFilterForm(self.request.GET or None)
        
        # Booking statistics
        user_bookings = Booking.objects.filter(user=self.request.user)
        context['total_bookings'] = user_bookings.count()
        context['upcoming_bookings'] = user_bookings.filter(
            status__in=[Booking.Status.PENDING, Booking.Status.CONFIRMED]
        ).count()
        context['completed_bookings'] = user_bookings.filter(
            status=Booking.Status.COMPLETED
        ).count()
        
        return context


class BookingDetailView(LoginRequiredMixin, DetailView):
    """
    Detail view for a single booking.
    """
    model = Booking
    template_name = 'bookings/booking_detail.html'
    context_object_name = 'booking'
    slug_url_kwarg = 'booking_number'
    slug_field = 'booking_number'

    def get_queryset(self):
        """
        Ensure users can only view their own bookings.
        """
        return Booking.objects.filter(user=self.request.user).select_related('tour')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        booking = self.get_object()
        context['title'] = f"{_('Booking')} #{booking.booking_number}"
        context['meta_description'] = _('View your booking details.')
        context['can_cancel'] = booking.can_be_cancelled
        context['can_modify'] = booking.can_be_modified
        return context


class BookingCreateView(LoginRequiredMixin, CreateView):
    """
    View for creating a new booking.
    """
    model = Booking
    form_class = BookingCreateForm
    template_name = 'bookings/booking_form.html'

    def dispatch(self, request, *args, **kwargs):
        """
        Get the tour from URL parameter.
        """
        self.tour = get_object_or_404(Tour, slug=self.kwargs['slug'], is_active=True)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        """
        Pass user and tour to the form.
        """
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        kwargs['tour'] = self.tour
        return kwargs

    def form_valid(self, form):
        """
        Handle valid form submission.
        """
        booking = form.save(commit=False)
        booking.user = self.request.user
        booking.tour = self.tour
        booking.save()
        
        messages.success(
            self.request,
            _('Your booking has been created successfully! Booking number: %(number)s') % {
                'number': booking.booking_number
            }
        )
        
        # Store booking number in session for confirmation page
        self.request.session['last_booking_number'] = booking.booking_number
        
        return redirect('bookings:booking_confirmation')

    def form_invalid(self, form):
        """
        Handle invalid form submission.
        """
        messages.error(
            self.request,
            _('Please correct the errors below.')
        )
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tour'] = self.tour
        context['title'] = _('Book Tour')
        context['meta_description'] = _('Complete your booking.')
        
        # Calculate price breakdown
        context['price_per_person'] = self.tour.price
        context['max_participants'] = self.tour.max_participants
        
        return context


class BookingUpdateView(LoginRequiredMixin, UpdateView):
    """
    View for updating an existing booking.
    """
    model = Booking
    form_class = BookingUpdateForm
    template_name = 'bookings/booking_update.html'
    slug_url_kwarg = 'booking_number'
    slug_field = 'booking_number'

    def get_queryset(self):
        """
        Ensure users can only modify their own bookings.
        """
        return Booking.objects.filter(user=self.request.user)

    def dispatch(self, request, *args, **kwargs):
        """
        Check if booking can be modified.
        """
        booking = self.get_object()
        if not booking.can_be_modified:
            messages.error(
                request,
                _('This booking cannot be modified.')
            )
            return redirect('bookings:booking_detail', booking_number=booking.booking_number)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """
        Handle valid form submission.
        """
        messages.success(
            self.request,
            _('Your booking has been updated successfully.')
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """
        Handle invalid form submission.
        """
        messages.error(
            self.request,
            _('Please correct the errors below.')
        )
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = _('Update Booking')
        context['booking'] = self.get_object()
        return context

    def get_success_url(self):
        return reverse_lazy(
            'bookings:booking_detail', 
            kwargs={'booking_number': self.object.booking_number}
        )


class BookingCancelView(LoginRequiredMixin, FormView):
    """
    View for cancelling a booking.
    """
    template_name = 'bookings/booking_cancel.html'
    form_class = BookingCancelForm

    def dispatch(self, request, *args, **kwargs):
        """
        Get the booking and check if it can be cancelled.
        """
        self.booking = get_object_or_404(
            Booking,
            booking_number=self.kwargs['booking_number'],
            user=request.user
        )
        
        if not self.booking.can_be_cancelled:
            messages.error(
                request,
                _('This booking cannot be cancelled.')
            )
            return redirect(
                'bookings:booking_detail', 
                booking_number=self.booking.booking_number
            )
        
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """
        Process the cancellation.
        """
        reason = form.cleaned_data.get('cancellation_reason', '')
        self.booking.cancel(reason=reason)
        
        messages.success(
            self.request,
            _('Your booking has been cancelled successfully.')
        )
        
        return redirect('bookings:booking_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['booking'] = self.booking
        context['title'] = _('Cancel Booking')
        context['meta_description'] = _('Cancel your booking.')
        return context


class BookingConfirmationView(LoginRequiredMixin, TemplateView):
    """
    Confirmation page after successful booking.
    """
    template_name = 'bookings/booking_confirmation.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get the last booking from session
        booking_number = self.request.session.get('last_booking_number')
        if booking_number:
            booking = Booking.objects.filter(
                booking_number=booking_number,
                user=self.request.user
            ).select_related('tour').first()
            context['booking'] = booking
        
        context['title'] = _('Booking Confirmed')
        context['meta_description'] = _('Your booking has been confirmed.')
        return context


# Function-based views for additional functionality

@login_required
def booking_invoice(request, booking_number):
    """
    Generate and display booking invoice.
    """
    booking = get_object_or_404(
        Booking,
        booking_number=booking_number,
        user=request.user
    )
    
    context = {
        'booking': booking,
        'title': f"{_('Invoice')} #{booking.booking_number}",
    }
    
    return render(request, 'bookings/booking_invoice.html', context)
