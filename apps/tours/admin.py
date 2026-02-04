"""
Admin configuration for tours app.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import Category, Tour, TourImage, Review


class TourImageInline(admin.TabularInline):
    """
    Inline admin for tour images.
    """
    model = TourImage
    extra = 1
    fields = ['image', 'caption', 'order', 'is_featured']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Admin interface for Category model.
    """
    list_display = ['name', 'slug', 'tour_count', 'is_active', 'order', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active', 'order']
    ordering = ['order', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'description')
        }),
        (_('Display'), {
            'fields': ('icon', 'image', 'order', 'is_active')
        }),
    )


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    """
    Admin interface for Tour model.
    """
    list_display = [
        'title', 'location', 'price', 'original_price', 'discount',
        'rating_stars', 'review_count', 'duration_display', 
        'is_active', 'is_featured', 'created_at'
    ]
    list_filter = [
        'is_active', 'is_featured', 'is_verified', 
        'categories', 'duration_unit', 'difficulty',
        'created_at'
    ]
    search_fields = [
        'title', 'description', 'location', 
        'highlights', 'inclusions'
    ]
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_active', 'is_featured', 'price']
    filter_horizontal = ['categories']
    date_hierarchy = 'created_at'
    inlines = [TourImageInline]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('title', 'slug', 'subtitle', 'description', 'categories')
        }),
        (_('Details'), {
            'fields': (
                'highlights', 'inclusions', 'exclusions',
                'duration_value', 'duration_unit', 'difficulty',
                'max_participants', 'min_participants',
                'age_restriction', 'languages'
            )
        }),
        (_('Location'), {
            'fields': ('location', 'meeting_point', 'latitude', 'longitude')
        }),
        (_('Pricing'), {
            'fields': ('price', 'original_price', 'currency')
        }),
        (_('Media'), {
            'fields': ('image',)
        }),
        (_('Status'), {
            'fields': ('is_active', 'is_featured', 'is_verified')
        }),
        (_('SEO'), {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['make_active', 'make_inactive', 'make_featured']
    
    def discount(self, obj):
        """
        Display discount percentage.
        """
        if obj.has_discount:
            return format_html(
                '<span class="badge bg-success">-{}%</span>',
                obj.discount_percentage
            )
        return '-'
    discount.short_description = _('Discount')
    
    def rating_stars(self, obj):
        """
        Display rating as stars.
        """
        stars = '★' * int(obj.rating) + '☆' * (5 - int(obj.rating))
        return format_html(
            '<span style="color: gold;">{}</span> <span class="text-muted">({})</span>',
            stars, obj.rating
        )
    rating_stars.short_description = _('Rating')
    
    @admin.action(description=_('Mark selected tours as active'))
    def make_active(self, request, queryset):
        """
        Admin action to mark tours as active.
        """
        queryset.update(is_active=True)
        self.message_user(
            request, 
            _('Selected tours have been marked as active.')
        )
    
    @admin.action(description=_('Mark selected tours as inactive'))
    def make_inactive(self, request, queryset):
        """
        Admin action to mark tours as inactive.
        """
        queryset.update(is_active=False)
        self.message_user(
            request, 
            _('Selected tours have been marked as inactive.')
        )
    
    @admin.action(description=_('Mark selected tours as featured'))
    def make_featured(self, request, queryset):
        """
        Admin action to mark tours as featured.
        """
        queryset.update(is_featured=True)
        self.message_user(
            request, 
            _('Selected tours have been marked as featured.')
        )


@admin.register(TourImage)
class TourImageAdmin(admin.ModelAdmin):
    """
    Admin interface for TourImage model.
    """
    list_display = ['tour', 'caption', 'order', 'is_featured', 'created_at']
    list_filter = ['is_featured', 'created_at']
    search_fields = ['tour__title', 'caption']
    list_editable = ['order', 'is_featured']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """
    Admin interface for Review model.
    """
    list_display = [
        'tour', 'user', 'rating', 'title_preview', 
        'is_approved', 'helpful_count', 'created_at'
    ]
    list_filter = ['is_approved', 'rating', 'created_at']
    search_fields = ['tour__title', 'user__email', 'comment']
    list_editable = ['is_approved']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        (None, {
            'fields': ('tour', 'user', 'rating', 'title', 'comment')
        }),
        (_('Moderation'), {
            'fields': ('is_approved', 'helpful_count')
        }),
    )
    
    actions = ['approve_reviews', 'reject_reviews']
    
    def title_preview(self, obj):
        """
        Display truncated title.
        """
        if obj.title:
            return obj.title[:50] + '...' if len(obj.title) > 50 else obj.title
        return '-'
    title_preview.short_description = _('Title')
    
    @admin.action(description=_('Approve selected reviews'))
    def approve_reviews(self, request, queryset):
        """
        Admin action to approve reviews.
        """
        queryset.update(is_approved=True)
        # Update tour ratings
        for review in queryset:
            review.tour.update_rating()
        self.message_user(
            request, 
            _('Selected reviews have been approved.')
        )
    
    @admin.action(description=_('Reject selected reviews'))
    def reject_reviews(self, request, queryset):
        """
        Admin action to reject reviews.
        """
        queryset.update(is_approved=False)
        # Update tour ratings
        for review in queryset:
            review.tour.update_rating()
        self.message_user(
            request, 
            _('Selected reviews have been rejected.')
        )
