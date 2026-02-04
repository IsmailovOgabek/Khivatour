"""
Models for tours app.
"""
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Category(models.Model):
    """
    Category model for organizing tours.
    """
    name = models.CharField(
        _('name'),
        max_length=100,
        unique=True,
        help_text=_('Category name (e.g., Adventure, Cultural, Food & Drink)')
    )
    slug = models.SlugField(
        _('slug'),
        max_length=100,
        unique=True,
        help_text=_('URL-friendly identifier for the category.')
    )
    description = models.TextField(
        _('description'),
        blank=True,
        help_text=_('Brief description of the category.')
    )
    icon = models.CharField(
        _('icon'),
        max_length=50,
        blank=True,
        help_text=_('Font Awesome icon class (e.g., fa-mountain)')
    )
    image = models.ImageField(
        _('image'),
        upload_to='categories/%Y/%m/',
        blank=True,
        null=True,
        help_text=_('Category image.')
    )
    is_active = models.BooleanField(
        _('active'),
        default=True,
        help_text=_('Whether this category is active and visible.')
    )
    order = models.PositiveIntegerField(
        _('order'),
        default=0,
        help_text=_('Display order for the category.')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('category')
        verbose_name_plural = _('categories')
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """
        Auto-generate slug if not provided.
        """
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('tours:category_detail', kwargs={'slug': self.slug})

    @property
    def tour_count(self):
        """
        Returns the number of active tours in this category.
        """
        return self.tours.filter(is_active=True).count()


class Tour(models.Model):
    """
    Tour model representing travel experiences and activities.
    """
    class DurationUnit(models.TextChoices):
        HOURS = 'hours', _('Hours')
        DAYS = 'days', _('Days')

    class DifficultyLevel(models.TextChoices):
        EASY = 'easy', _('Easy')
        MODERATE = 'moderate', _('Moderate')
        CHALLENGING = 'challenging', _('Challenging')
        EXTREME = 'extreme', _('Extreme')

    # Basic Information
    title = models.CharField(
        _('title'),
        max_length=200,
        help_text=_('Tour title (e.g., "Sunset Sailing in Barcelona")')
    )
    slug = models.SlugField(
        _('slug'),
        max_length=200,
        unique=True,
        help_text=_('URL-friendly identifier for the tour.')
    )
    subtitle = models.CharField(
        _('subtitle'),
        max_length=300,
        blank=True,
        help_text=_('Short catchy subtitle for the tour.')
    )
    description = models.TextField(
        _('description'),
        help_text=_('Detailed description of the tour.')
    )
    highlights = models.TextField(
        _('highlights'),
        blank=True,
        help_text=_('Key highlights of the tour (one per line).')
    )
    inclusions = models.TextField(
        _('inclusions'),
        blank=True,
        help_text=_('What is included in the tour (one per line).')
    )
    exclusions = models.TextField(
        _('exclusions'),
        blank=True,
        help_text=_('What is not included in the tour (one per line).')
    )

    # Categorization
    categories = models.ManyToManyField(
        Category,
        related_name='tours',
        verbose_name=_('categories'),
        help_text=_('Select one or more categories for this tour.')
    )

    # Location
    location = models.CharField(
        _('location'),
        max_length=200,
        help_text=_('Main location (e.g., "Barcelona, Spain")')
    )
    meeting_point = models.TextField(
        _('meeting point'),
        blank=True,
        help_text=_('Detailed meeting point instructions.')
    )
    latitude = models.DecimalField(
        _('latitude'),
        max_digits=10,
        decimal_places=8,
        blank=True,
        null=True,
        help_text=_('Latitude for map display.')
    )
    longitude = models.DecimalField(
        _('longitude'),
        max_digits=11,
        decimal_places=8,
        blank=True,
        null=True,
        help_text=_('Longitude for map display.')
    )

    # Pricing
    price = models.DecimalField(
        _('price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Price per person.')
    )
    original_price = models.DecimalField(
        _('original price'),
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)],
        help_text=_('Original price before discount (if applicable).')
    )
    currency = models.CharField(
        _('currency'),
        max_length=3,
        default='USD',
        help_text=_('Currency code (e.g., USD, EUR, GBP)')
    )

    # Duration
    duration_value = models.PositiveIntegerField(
        _('duration value'),
        default=1,
        help_text=_('Duration number (e.g., 3 for 3 hours)')
    )
    duration_unit = models.CharField(
        _('duration unit'),
        max_length=10,
        choices=DurationUnit.choices,
        default=DurationUnit.HOURS,
        help_text=_('Duration unit.')
    )

    # Details
    max_participants = models.PositiveIntegerField(
        _('max participants'),
        default=20,
        help_text=_('Maximum number of participants per tour.')
    )
    min_participants = models.PositiveIntegerField(
        _('min participants'),
        default=1,
        help_text=_('Minimum number of participants required.')
    )
    difficulty = models.CharField(
        _('difficulty'),
        max_length=20,
        choices=DifficultyLevel.choices,
        default=DifficultyLevel.EASY,
        help_text=_('Difficulty level of the tour.')
    )
    age_restriction = models.CharField(
        _('age restriction'),
        max_length=50,
        blank=True,
        help_text=_('Age restrictions (e.g., "18+", "All ages")')
    )
    languages = models.CharField(
        _('languages'),
        max_length=200,
        default='English',
        help_text=_('Languages offered (comma-separated).')
    )

    # Media
    image = models.ImageField(
        _('main image'),
        upload_to='tours/main/%Y/%m/',
        help_text=_('Main tour image (recommended: 1200x800px).')
    )
    gallery = models.ManyToManyField(
        'TourImage',
        blank=True,
        related_name='tour_gallery',
        verbose_name=_('gallery images')
    )

    # Ratings and Reviews
    rating = models.DecimalField(
        _('rating'),
        max_digits=3,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        help_text=_('Average rating (0-5).')
    )
    review_count = models.PositiveIntegerField(
        _('review count'),
        default=0,
        help_text=_('Total number of reviews.')
    )

    # Status
    is_active = models.BooleanField(
        _('active'),
        default=True,
        help_text=_('Whether this tour is available for booking.')
    )
    is_featured = models.BooleanField(
        _('featured'),
        default=False,
        help_text=_('Featured tours appear on the homepage.')
    )
    is_verified = models.BooleanField(
        _('verified'),
        default=False,
        help_text=_('Verified tours have been checked by our team.')
    )

    # SEO
    meta_title = models.CharField(
        _('meta title'),
        max_length=200,
        blank=True,
        help_text=_('SEO meta title.')
    )
    meta_description = models.TextField(
        _('meta description'),
        blank=True,
        help_text=_('SEO meta description.')
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('tour')
        verbose_name_plural = _('tours')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_featured']),
            models.Index(fields=['rating']),
            models.Index(fields=['price']),
            models.Index(fields=['location']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        """
        Auto-generate slug if not provided.
        """
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Tour.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('tours:tour_detail', kwargs={'slug': self.slug})

    @property
    def duration_display(self):
        """
        Returns formatted duration string.
        """
        unit = _('hour') if self.duration_unit == 'hours' else _('day')
        if self.duration_value > 1:
            unit = _('hours') if self.duration_unit == 'hours' else _('days')
        return f"{self.duration_value} {unit}"

    @property
    def discount_percentage(self):
        """
        Returns discount percentage if original price exists.
        """
        if self.original_price and self.original_price > self.price:
            return int(((self.original_price - self.price) / self.original_price) * 100)
        return 0

    @property
    def has_discount(self):
        """
        Returns True if tour has a discount.
        """
        return self.discount_percentage > 0

    def update_rating(self):
        """
        Recalculate and update the average rating.
        """
        reviews = self.reviews.filter(is_approved=True)
        if reviews.exists():
            self.rating = reviews.aggregate(
                avg_rating=models.Avg('rating')
            )['avg_rating'] or 0
            self.review_count = reviews.count()
        else:
            self.rating = 0
            self.review_count = 0
        self.save(update_fields=['rating', 'review_count'])


class TourImage(models.Model):
    """
    Model for tour gallery images.
    """
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name=_('tour')
    )
    image = models.ImageField(
        _('image'),
        upload_to='tours/gallery/%Y/%m/',
        help_text=_('Gallery image.')
    )
    caption = models.CharField(
        _('caption'),
        max_length=200,
        blank=True,
        help_text=_('Image caption.')
    )
    order = models.PositiveIntegerField(
        _('order'),
        default=0,
        help_text=_('Display order.')
    )
    is_featured = models.BooleanField(
        _('featured'),
        default=False,
        help_text=_('Featured image in gallery.')
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('tour image')
        verbose_name_plural = _('tour images')
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.tour.title} - Image {self.id}"


class Review(models.Model):
    """
    Model for tour reviews and ratings.
    """
    tour = models.ForeignKey(
        Tour,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name=_('tour')
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name=_('user')
    )
    rating = models.PositiveSmallIntegerField(
        _('rating'),
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text=_('Rating from 1 to 5 stars.')
    )
    title = models.CharField(
        _('title'),
        max_length=200,
        blank=True,
        help_text=_('Review title.')
    )
    comment = models.TextField(
        _('comment'),
        help_text=_('Your review comment.')
    )
    is_approved = models.BooleanField(
        _('approved'),
        default=True,
        help_text=_('Whether this review is approved and visible.')
    )
    helpful_count = models.PositiveIntegerField(
        _('helpful count'),
        default=0,
        help_text=_('Number of users who found this review helpful.')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('review')
        verbose_name_plural = _('reviews')
        ordering = ['-created_at']
        unique_together = ['tour', 'user']
        indexes = [
            models.Index(fields=['tour', 'is_approved']),
            models.Index(fields=['rating']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.tour.title} ({self.rating}★)"

    def save(self, *args, **kwargs):
        """
        Update tour rating after saving review.
        """
        super().save(*args, **kwargs)
        self.tour.update_rating()

    def delete(self, *args, **kwargs):
        """
        Update tour rating after deleting review.
        """
        tour = self.tour
        super().delete(*args, **kwargs)
        tour.update_rating()
