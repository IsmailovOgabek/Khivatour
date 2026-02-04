"""
URL configuration for tours app.
"""
from django.urls import path

from . import views

app_name = 'tours'

urlpatterns = [
    # Home page
    path('', views.HomeView.as_view(), name='home'),
    
    # Tour listing
    path('tours/', views.TourListView.as_view(), name='tour_list'),
    
    # Tour detail
    path('tour/<slug:slug>/', views.TourDetailView.as_view(), name='tour_detail'),
    
    # Category detail
    path('category/<slug:slug>/', views.CategoryDetailView.as_view(), name='category_detail'),
    
    # Review
    path('tour/<slug:slug>/review/', views.ReviewCreateView.as_view(), name='review_create'),
    
    # Search
    path('search/', views.SearchResultsView.as_view(), name='search'),
]
