"""
Signals for accounts app.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


@receiver(post_save, sender=User)
def send_welcome_email(sender, instance, created, **kwargs):
    """
    Send welcome email to newly registered users.
    """
    if created and not instance.is_superuser:
        try:
            subject = 'Welcome to GetYourGuide Clone!'
            message = f"""
            Hi {instance.first_name or instance.email},

            Welcome to GetYourGuide Clone! We're excited to have you on board.

            Start exploring amazing tours and experiences around the world.

            Best regards,
            The GetYourGuide Clone Team
            """
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.email],
                fail_silently=True,
            )
            logger.info(f'Welcome email sent to {instance.email}')
        except Exception as e:
            logger.error(f'Failed to send welcome email to {instance.email}: {str(e)}')


@receiver(post_save, sender=User)
def create_user_profile_notification(sender, instance, created, **kwargs):
    """
    Log user creation for analytics purposes.
    """
    if created:
        logger.info(f'New user registered: {instance.email}')
