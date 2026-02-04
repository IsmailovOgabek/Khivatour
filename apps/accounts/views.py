"""
Views for user authentication and profile management.
"""
from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DetailView
from django.utils.translation import gettext_lazy as _

from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    UserProfileForm,
    UserPasswordChangeForm,
    UserPasswordResetForm,
    UserSetPasswordForm,
)
from .models import User


class UserRegisterView(CreateView):
    """
    View for user registration.
    """
    model = User
    form_class = UserRegistrationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('tours:home')

    def dispatch(self, request, *args, **kwargs):
        """
        Redirect authenticated users to home page.
        """
        if request.user.is_authenticated:
            return redirect('tours:home')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """
        Handle valid form submission.
        """
        response = super().form_valid(form)
        # Log the user in after registration
        login(self.request, self.object)
        messages.success(
            self.request,
            _('Welcome! Your account has been created successfully.')
        )
        return response

    def form_invalid(self, form):
        """
        Handle invalid form submission.
        """
        messages.error(
            self.request,
            _('Please correct the errors below.')
        )
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('Register')
        context['meta_description'] = _('Create your account and start booking amazing tours.')
        return context


class UserLoginView(LoginView):
    """
    View for user login.
    """
    form_class = UserLoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        """
        Handle successful login.
        """
        remember_me = form.cleaned_data.get('remember_me')
        if not remember_me:
            # Session expires when browser closes
            self.request.session.set_expiry(0)
        else:
            # Session lasts for 2 weeks
            self.request.session.set_expiry(1209600)
        
        messages.success(
            self.request,
            _('Welcome back, {}!').format(form.get_user().get_short_name())
        )
        return super().form_valid(form)

    def form_invalid(self, form):
        """
        Handle invalid login.
        """
        messages.error(
            self.request,
            _('Invalid email or password. Please try again.')
        )
        return super().form_invalid(form)

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('Login')
        context['meta_description'] = _('Sign in to your account to manage your bookings.')
        return context


class UserLogoutView(LogoutView):
    """
    View for user logout.
    """
    next_page = 'tours:home'

    def dispatch(self, request, *args, **kwargs):
        """
        Show logout message.
        """
        if request.user.is_authenticated:
            messages.info(request, _('You have been logged out successfully.'))
        return super().dispatch(request, *args, **kwargs)


class UserProfileView(LoginRequiredMixin, DetailView):
    """
    View for displaying user profile.
    """
    model = User
    template_name = 'accounts/profile.html'
    context_object_name = 'profile_user'

    def get_object(self, queryset=None):
        """
        Return the current user.
        """
        return self.request.user

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('My Profile')
        context['meta_description'] = _('View and manage your profile information.')
        context['recent_bookings'] = self.request.user.bookings.select_related('tour')[:5]
        context['recent_reviews'] = self.request.user.reviews.select_related('tour')[:5]
        return context


class UserProfileUpdateView(LoginRequiredMixin, UpdateView):
    """
    View for updating user profile.
    """
    model = User
    form_class = UserProfileForm
    template_name = 'accounts/profile_edit.html'
    success_url = reverse_lazy('accounts:profile')

    def get_object(self, queryset=None):
        """
        Return the current user.
        """
        return self.request.user

    def form_valid(self, form):
        """
        Handle valid form submission.
        """
        messages.success(
            self.request,
            _('Your profile has been updated successfully.')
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

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('Edit Profile')
        context['meta_description'] = _('Update your profile information.')
        return context


class UserPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    """
    View for changing user password.
    """
    form_class = UserPasswordChangeForm
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:profile')

    def form_valid(self, form):
        """
        Handle valid form submission.
        """
        response = super().form_valid(form)
        # Keep the user logged in after password change
        update_session_auth_hash(self.request, form.user)
        messages.success(
            self.request,
            _('Your password has been changed successfully.')
        )
        return response

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('Change Password')
        context['meta_description'] = _('Change your account password.')
        return context


class UserPasswordResetView(PasswordResetView):
    """
    View for requesting password reset.
    """
    form_class = UserPasswordResetForm
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    subject_template_name = 'accounts/password_reset_subject.txt'
    success_url = reverse_lazy('accounts:password_reset_done')

    def form_valid(self, form):
        """
        Handle valid form submission.
        """
        messages.success(
            self.request,
            _('Password reset instructions have been sent to your email.')
        )
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('Reset Password')
        context['meta_description'] = _('Reset your account password.')
        return context


class UserPasswordResetDoneView(PasswordResetDoneView):
    """
    View displayed after password reset email is sent.
    """
    template_name = 'accounts/password_reset_done.html'

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('Password Reset Sent')
        return context


class UserPasswordResetConfirmView(PasswordResetConfirmView):
    """
    View for confirming password reset.
    """
    form_class = UserSetPasswordForm
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('accounts:password_reset_complete')

    def form_valid(self, form):
        """
        Handle valid form submission.
        """
        messages.success(
            self.request,
            _('Your password has been reset successfully. You can now log in with your new password.')
        )
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('Set New Password')
        context['meta_description'] = _('Set your new account password.')
        return context


class UserPasswordResetCompleteView(PasswordResetCompleteView):
    """
    View displayed after password reset is complete.
    """
    template_name = 'accounts/password_reset_complete.html'

    def get_context_data(self, **kwargs):
        """
        Add extra context to the template.
        """
        context = super().get_context_data(**kwargs)
        context['title'] = _('Password Reset Complete')
        return context


# Custom LoginRequiredMixin for class-based views
class LoginRequiredMixin:
    """
    Mixin that requires the user to be logged in.
    """
    @classmethod
    def as_view(cls, **initkwargs):
        view = super().as_view(**initkwargs)
        return login_required(view)
