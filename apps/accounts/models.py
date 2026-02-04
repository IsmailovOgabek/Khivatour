"""
Custom User model for GetYourGuide Clone.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User model with additional fields for travel booking platform.
    """
    email = models.EmailField(
        _('email address'),
        unique=True,
        help_text=_('Required. A valid email address.')
    )
    phone_number = models.CharField(
        _('phone number'),
        max_length=20,
        blank=True,
        help_text=_('Contact phone number for booking confirmations.')
    )
    avatar = models.ImageField(
        _('profile picture'),
        upload_to='avatars/%Y/%m/',
        blank=True,
        null=True,
        help_text=_('Upload a profile picture.')
    )
    bio = models.TextField(
        _('bio'),
        max_length=500,
        blank=True,
        help_text=_('Tell us a little about yourself.')
    )
    birth_date = models.DateField(
        _('birth date'),
        blank=True,
        null=True,
        help_text=_('Your date of birth.')
    )
    country = models.CharField(
        _('country'),
        max_length=100,
        blank=True,
        help_text=_('Your country of residence.')
    )
    city = models.CharField(
        _('city'),
        max_length=100,
        blank=True,
        help_text=_('Your city of residence.')
    )
    is_verified = models.BooleanField(
        _('verified'),
        default=False,
        help_text=_('Designates whether the user has verified their email.')
    )
    newsletter_subscribed = models.BooleanField(
        _('newsletter subscribed'),
        default=True,
        help_text=_('Subscribe to our newsletter for exclusive deals.')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Use email as the primary identifier
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['-date_joined']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['username']),
        ]

    def __str__(self):
        return self.email

    def get_absolute_url(self):
        return reverse('accounts:profile')

    def get_full_name(self):
        """
        Returns the full name of the user.
        """
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name or self.email

    def get_short_name(self):
        """
        Returns the short name of the user.
        """
        return self.first_name or self.email

    def get_avatar_url(self):
        """
        Returns the URL of the user's avatar or a default avatar.
        """
        if self.avatar:
            return self.avatar.url
        return '/static/images/default-avatar.png'

    @property
    def total_bookings(self):
        """
        Returns the total number of bookings made by the user.
        """
        return self.bookings.count()

    @property
    def total_reviews(self):
        """
        Returns the total number of reviews written by the user.
        """
        return self.reviews.count()
