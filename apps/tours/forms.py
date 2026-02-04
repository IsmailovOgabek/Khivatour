"""
Forms for tours app.
"""
from django import forms
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _

from .models import Review, Tour


class ReviewForm(forms.ModelForm):
    """
    Form for submitting tour reviews.
    """
    rating = forms.ChoiceField(
        choices=[(i, f'{i} ★') for i in range(1, 6)],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label=_('Your Rating'),
        help_text=_('Select a rating from 1 to 5 stars.')
    )
    title = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('Review title (optional)')
        }),
        label=_('Title')
    )
    comment = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': _('Share your experience with this tour...')
        }),
        label=_('Your Review'),
        help_text=_('Tell others about your experience.')
    )

    class Meta:
        model = Review
        fields = ['rating', 'title', 'comment']

    def clean_rating(self):
        """
        Validate rating is between 1 and 5.
        """
        rating = int(self.cleaned_data.get('rating'))
        if rating < 1 or rating > 5:
            raise forms.ValidationError(_('Rating must be between 1 and 5.'))
        return rating


class TourSearchForm(forms.Form):
    """
    Form for searching tours.
    """
    q = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('Search tours, destinations...'),
            'autocomplete': 'off'
        }),
        label=_('Search')
    )
    location = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': _('Where to?'),
            'autocomplete': 'off'
        }),
        label=_('Location')
    )
    category = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label=_('All Categories'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label=_('Category')
    )
    min_price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': _('Min price'),
            'min': '0'
        }),
        label=_('Min Price'),
        validators=[MinValueValidator(0)]
    )
    max_price = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': _('Max price'),
            'min': '0'
        }),
        label=_('Max Price'),
        validators=[MinValueValidator(0)]
    )
    duration = forms.ChoiceField(
        choices=[
            ('', _('Any Duration')),
            ('1-3', _('1-3 Hours')),
            ('3-6', _('3-6 Hours')),
            ('6-12', _('6-12 Hours')),
            ('12+', _('12+ Hours / Multi-day')),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label=_('Duration')
    )
    rating = forms.ChoiceField(
        choices=[
            ('', _('Any Rating')),
            ('4.5', _('4.5+ Excellent')),
            ('4.0', _('4.0+ Very Good')),
            ('3.0', _('3.0+ Good')),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label=_('Rating')
    )
    sort_by = forms.ChoiceField(
        choices=[
            ('-created_at', _('Newest First')),
            ('price', _('Price: Low to High')),
            ('-price', _('Price: High to Low')),
            ('-rating', _('Highest Rated')),
            ('-review_count', _('Most Reviewed')),
        ],
        required=False,
        initial='-created_at',
        widget=forms.HiddenInput(),
        label=_('Sort By')
    )

    def __init__(self, *args, **kwargs):
        """
        Initialize form with category queryset.
        """
        super().__init__(*args, **kwargs)
        from .models import Category
        self.fields['category'].queryset = Category.objects.filter(is_active=True)

    def clean(self):
        """
        Validate that min_price is less than max_price.
        """
        cleaned_data = super().clean()
        min_price = cleaned_data.get('min_price')
        max_price = cleaned_data.get('max_price')

        if min_price and max_price and min_price > max_price:
            raise forms.ValidationError(
                _('Minimum price cannot be greater than maximum price.')
            )

        return cleaned_data


class TourFilterForm(forms.Form):
    """
    Simple form for filtering tours on listing pages.
    """
    sort = forms.ChoiceField(
        choices=[
            ('featured', _('Featured')),
            ('price_low', _('Price: Low to High')),
            ('price_high', _('Price: High to Low')),
            ('rating', _('Highest Rated')),
            ('newest', _('Newest')),
        ],
        required=False,
        initial='featured',
        widget=forms.Select(attrs={
            'class': 'form-select form-select-sm',
            'onchange': 'this.form.submit()'
        }),
        label=_('Sort by')
    )
