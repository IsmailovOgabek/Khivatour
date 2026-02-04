"""
Views for tours app.
"""
from django.db.models import Q, Avg, Count
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, 
    DetailView, 
    CreateView,
    TemplateView,
)
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from .models import Tour, Category, Review
from .forms import ReviewForm, TourSearchForm, TourFilterForm


class HomeView(TemplateView):
    """
    Home page view with featured tours and categories.
    """
    template_name = 'tours/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = _('Discover Amazing Tours & Experiences')
        context['meta_description'] = _(
            'Book the best tours, activities, and experiences worldwide. '
            'Find top-rated tours with instant confirmation.'
        )
        
        # Featured tours
        context['featured_tours'] = Tour.objects.filter(
            is_active=True, 
            is_featured=True
        ).select_related().prefetch_related('categories')[:6]
        
        # Popular tours (by rating and review count)
        context['popular_tours'] = Tour.objects.filter(
            is_active=True
        ).annotate(
            popularity_score=Avg('rating') * Count('reviews')
        ).order_by('-popularity_score')[:8]
        
        # Newest tours
        context['newest_tours'] = Tour.objects.filter(
            is_active=True
        ).order_by('-created_at')[:4]
        
        # Search form
        context['search_form'] = TourSearchForm()
        
        return context


class TourListView(ListView):
    """
    List view for all tours with search and filter functionality.
    """
    model = Tour
    template_name = 'tours/tour_list.html'
    context_object_name = 'tours'
    paginate_by = settings.PAGINATE_BY if hasattr(settings, 'PAGINATE_BY') else 9

    def get_queryset(self):
        """
        Filter tours based on search parameters.
        """
        queryset = Tour.objects.filter(is_active=True).prefetch_related('categories')
        
        # Get search parameters
        form = TourSearchForm(self.request.GET)
        if form.is_valid():
            data = form.cleaned_data
            
            # Text search
            if data.get('q'):
                q = data['q']
                queryset = queryset.filter(
                    Q(title__icontains=q) |
                    Q(description__icontains=q) |
                    Q(location__icontains=q) |
                    Q(highlights__icontains=q)
                )
            
            # Location filter
            if data.get('location'):
                queryset = queryset.filter(
                    location__icontains=data['location']
                )
            
            # Category filter
            if data.get('category'):
                queryset = queryset.filter(categories=data['category'])
            
            # Price range filter
            if data.get('min_price'):
                queryset = queryset.filter(price__gte=data['min_price'])
            if data.get('max_price'):
                queryset = queryset.filter(price__lte=data['max_price'])
            
            # Duration filter
            if data.get('duration'):
                duration = data['duration']
                if duration == '1-3':
                    queryset = queryset.filter(
                        duration_unit='hours',
                        duration_value__lte=3
                    )
                elif duration == '3-6':
                    queryset = queryset.filter(
                        duration_unit='hours',
                        duration_value__gt=3,
                        duration_value__lte=6
                    )
                elif duration == '6-12':
                    queryset = queryset.filter(
                        duration_unit='hours',
                        duration_value__gt=6,
                        duration_value__lte=12
                    )
                elif duration == '12+':
                    queryset = queryset.filter(
                        Q(duration_unit='days') |
                        Q(duration_value__gt=12)
                    )
            
            # Rating filter
            if data.get('rating'):
                queryset = queryset.filter(rating__gte=float(data['rating']))
            
            # Sorting
            sort_by = data.get('sort_by', '-created_at')
            queryset = queryset.order_by(sort_by)
        else:
            # Default ordering
            queryset = queryset.order_by('-is_featured', '-rating', '-created_at')
        
        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = _('Explore Tours & Activities')
        context['meta_description'] = _(
            'Browse our collection of amazing tours and experiences. '
            'Find the perfect activity for your next adventure.'
        )
        context['search_form'] = TourSearchForm(self.request.GET or None)
        context['filter_form'] = TourFilterForm(self.request.GET or None)
        context['total_results'] = self.get_queryset().count()
        context['is_search'] = bool(self.request.GET)
        return context


class CategoryDetailView(DetailView):
    """
    Detail view for a category showing all tours in that category.
    """
    model = Category
    template_name = 'tours/category_detail.html'
    context_object_name = 'category'
    slug_url_kwarg = 'slug'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category = self.get_object()
        context['title'] = f"{category.name} - {_('Tours & Activities')}"
        context['meta_description'] = category.description or _(
            f'Explore {category.name} tours and activities. '
            f'Book your next adventure today.'
        )
        
        # Get tours in this category
        tours = Tour.objects.filter(
            categories=category,
            is_active=True
        ).order_by('-is_featured', '-rating')
        
        context['tours'] = tours
        context['tour_count'] = tours.count()
        
        return context


class TourDetailView(DetailView):
    """
    Detail view for a single tour with booking form and reviews.
    """
    model = Tour
    template_name = 'tours/tour_detail.html'
    context_object_name = 'tour'
    slug_url_kwarg = 'slug'

    def get_queryset(self):
        """
        Prefetch related data for optimization.
        """
        return Tour.objects.filter(is_active=True).prefetch_related(
            'categories', 
            'images',
            'reviews__user'
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tour = self.get_object()
        
        # SEO
        context['title'] = tour.meta_title or tour.title
        context['meta_description'] = tour.meta_description or tour.description[:160]
        
        # Reviews
        context['reviews'] = tour.reviews.filter(
            is_approved=True
        ).select_related('user')[:10]
        context['review_count'] = tour.review_count
        
        # Review form for logged-in users
        if self.request.user.is_authenticated:
            # Check if user has already reviewed
            context['user_has_reviewed'] = tour.reviews.filter(
                user=self.request.user
            ).exists()
            
            # Check if user has booked this tour
            context['user_has_booked'] = self.request.user.bookings.filter(
                tour=tour,
                status__in=['confirmed', 'completed']
            ).exists()
            
            if not context['user_has_reviewed'] and context['user_has_booked']:
                context['review_form'] = ReviewForm()
        
        # Related tours (same category, excluding current)
        context['related_tours'] = Tour.objects.filter(
            categories__in=tour.categories.all(),
            is_active=True
        ).exclude(
            id=tour.id
        ).distinct()[:4]
        
        # Highlights as list
        if tour.highlights:
            context['highlights_list'] = [
                h.strip() for h in tour.highlights.split('\n') if h.strip()
            ]
        
        # Inclusions as list
        if tour.inclusions:
            context['inclusions_list'] = [
                i.strip() for i in tour.inclusions.split('\n') if i.strip()
            ]
        
        # Exclusions as list
        if tour.exclusions:
            context['exclusions_list'] = [
                e.strip() for e in tour.exclusions.split('\n') if e.strip()
            ]
        
        # Languages as list
        if tour.languages:
            context['languages_list'] = [
                l.strip() for l in tour.languages.split(',') if l.strip()
            ]
        
        return context


class ReviewCreateView(LoginRequiredMixin, CreateView):
    """
    View for creating a new review.
    """
    model = Review
    form_class = ReviewForm
    template_name = 'tours/review_form.html'

    def dispatch(self, request, *args, **kwargs):
        """
        Check if user has booked the tour before allowing review.
        """
        self.tour = get_object_or_404(Tour, slug=self.kwargs['slug'], is_active=True)
        
        # Check if user has already reviewed
        if Review.objects.filter(tour=self.tour, user=request.user).exists():
            messages.warning(request, _('You have already reviewed this tour.'))
            return redirect('tours:tour_detail', slug=self.tour.slug)
        
        # Check if user has booked this tour
        has_booked = request.user.bookings.filter(
            tour=self.tour,
            status__in=['confirmed', 'completed']
        ).exists()
        
        if not has_booked:
            messages.error(
                request, 
                _('You can only review tours you have booked.')
            )
            return redirect('tours:tour_detail', slug=self.tour.slug)
        
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """
        Set the tour and user before saving.
        """
        form.instance.tour = self.tour
        form.instance.user = self.request.user
        
        messages.success(
            self.request,
            _('Thank you! Your review has been submitted.')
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

    def get_success_url(self):
        """
        Redirect to the tour detail page.
        """
        return reverse_lazy('tours:tour_detail', kwargs={'slug': self.tour.slug})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tour'] = self.tour
        context['title'] = _('Write a Review')
        return context


class SearchResultsView(ListView):
    """
    View for displaying search results.
    """
    model = Tour
    template_name = 'tours/search_results.html'
    context_object_name = 'tours'
    paginate_by = 9

    def get_queryset(self):
        """
        Search tours based on query.
        """
        queryset = Tour.objects.filter(is_active=True)
        query = self.request.GET.get('q', '')
        
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(location__icontains=query) |
                Q(categories__name__icontains=query)
            ).distinct()
        
        return queryset.order_by('-rating', '-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get('q', '')
        context['title'] = _('Search Results')
        context['search_query'] = query
        context['total_results'] = self.get_queryset().count()
        context['search_form'] = TourSearchForm(self.request.GET or None)
        return context
