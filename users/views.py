from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.views import LoginView
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils.translation import gettext as _
from .forms import CustomUserCreationForm, ProfileUpdateForm


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _('🎉 Welcome! Your citizen account has been created.'))
            return redirect('citizen_dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'users/register.html', {'form': form})


class SmartLoginView(LoginView):
    template_name = 'users/login.html'

    def get_success_url(self):
        user = self.request.user
        if user.role == 'ADMIN' or user.is_superuser:
            return reverse_lazy('admin_analytics')
        elif user.role == 'OFFICIAL':
            return reverse_lazy('department_dashboard')
        return reverse_lazy('citizen_dashboard')


def custom_logout(request):
    logout(request)
    messages.info(request, _('You have been logged out successfully.'))
    return redirect('login')


@login_required
def profile(request):
    """Citizen (and official) profile — edit details & change password."""
    pw_form      = PasswordChangeForm(user=request.user)
    profile_form = ProfileUpdateForm(instance=request.user)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'update_profile':
            profile_form = ProfileUpdateForm(request.POST, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, _('✅ Profile updated successfully.'))
                return redirect('profile')

        elif action == 'change_password':
            pw_form = PasswordChangeForm(user=request.user, data=request.POST)
            if pw_form.is_valid():
                user = pw_form.save()
                update_session_auth_hash(request, user)  # keep logged in
                messages.success(request, _('✅ Password changed successfully.'))
                return redirect('profile')

    context = {
        'profile_form': profile_form,
        'pw_form':      pw_form,
    }
    return render(request, 'users/profile.html', context)
