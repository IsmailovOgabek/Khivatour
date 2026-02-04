"""
Signals for bookings app.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
import logging

from .models import Booking

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Booking)
def send_booking_confirmation(sender, instance, created, **kwargs):
    """
    Send confirmation email when a new booking is created.
    """
    if created:
        try:
            subject = f'Booking Confirmation - {instance.booking_number}'
            message = f'''
            Dear {instance.contact_name},

            Thank you for your booking! Here are your booking details:

            Booking Number: {instance.booking_number}
            Tour: {instance.tour.title}
            Date: {instance.booking_date}
            Number of Persons: {instance.number_of_persons}
            Total Price: ${instance.total_price}

            Meeting Point: {instance.tour.meeting_point or 'Will be sent closer to the date'}

            If you have any questions, please contact us.

            Best regards,
            The GetYourGuide Clone Team
            '''
            
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.contact_email],
                fail_silently=True,
            )
            
            # Mark confirmation as sent
            instance.confirmation_sent = True
            instance.confirmation_sent_at = timezone.now()
            instance.save(update_fields=['confirmation_sent', 'confirmation_sent_at'])
            
            logger.info(f'Booking confirmation sent for {instance.booking_number}')
            
        except Exception as e:
            logger.error(f'Failed to send booking confirmation: {str(e)}')


@receiver(post_save, sender=Booking)
def log_booking_activity(sender, instance, created, **kwargs):
    """
    Log booking activity for analytics.
    """
    if created:
        logger.info(
            f'New booking created: {instance.booking_number} '
            f'by {instance.user.email} for {instance.tour.title}'
        )
    else:
        logger.info(
            f'Booking updated: {instance.booking_number} '
            f'Status: {instance.status}'
        )
