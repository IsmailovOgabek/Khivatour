"""
URL configuration for bookings app.
"""
from django.urls import path

from . import views

app_name = 'bookings'

urlpatterns = [
    # Booking list
    path('', views.BookingListView.as_view(), name='booking_list'),
    
    # Booking detail
    path('<slug:booking_number>/', views.BookingDetailView.as_view(), name='booking_detail'),
    
    # Create booking
    path('create/<slug:slug>/', views.BookingCreateView.as_view(), name='booking_create'),
    
    # Update booking
    path('<slug:booking_number>/update/', views.BookingUpdateView.as_view(), name='booking_update'),
    
    # Cancel booking
    path('<slug:booking_number>/cancel/', views.BookingCancelView.as_view(), name='booking_cancel'),
    
    # Confirmation
    path('confirmation/success/', views.BookingConfirmationView.as_view(), name='booking_confirmation'),
    
    # Invoice
    path('<slug:booking_number>/invoice/', views.booking_invoice, name='booking_invoice'),
]
