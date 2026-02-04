"""
Context processors for tours app.
"""
from .models import Category, Tour


def categories_processor(request):
    """
    Add active categories to all template contexts.
    """
    categories = Category.objects.filter(
        is_active=True
    ).order_by('order', 'name')[:10]
    
    return {
        'header_categories': categories,
        'all_categories': categories,
    }


def popular_tours_processor(request):
    """
    Add popular tours to all template contexts.
    """
    popular_tours = Tour.objects.filter(
        is_active=True
    ).order_by('-rating', '-review_count')[:4]
    
    return {
        'sidebar_popular_tours': popular_tours,
    }


def search_context_processor(request):
    """
    Add search form to all template contexts.
    """
    from .forms import TourSearchForm
    
    return {
        'header_search_form': TourSearchForm(),
    }
