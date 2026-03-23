import re
from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import CustomUser

PHONE_RE = re.compile(r'^[6-9]\d{9}$')


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
    )

    class Meta:
        model  = CustomUser
        fields = ('username', 'email', 'phone_number', 'password1', 'password2')
        widgets = {
            'username':     forms.TextInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '10-digit mobile',
                'maxlength': '10',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs['class'] = 'form-control'
        self.fields['password2'].widget.attrs['class'] = 'form-control'

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number', '').strip()
        if phone and not PHONE_RE.match(phone):
            raise ValidationError(_('Enter a valid 10-digit Indian mobile number (starts with 6–9).'))
        return phone

    def clean_email(self):
        email = self.cleaned_data.get('email', '').lower()
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError(_('This email address is already registered.'))
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role  = CustomUser.Role.CITIZEN
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class ProfileUpdateForm(forms.ModelForm):
    """For citizens/officials to update their own profile info."""
    class Meta:
        model  = CustomUser
        fields = ('first_name', 'last_name', 'email', 'phone_number')
        widgets = {
            'first_name':   forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':    forms.TextInput(attrs={'class': 'form-control'}),
            'email':        forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '10-digit mobile', 'maxlength': '10'
            }),
        }

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number', '').strip()
        if phone and not PHONE_RE.match(phone):
            raise ValidationError(_('Enter a valid 10-digit Indian mobile number.'))
        return phone

    def clean_email(self):
        email = self.cleaned_data.get('email', '').lower()
        qs = CustomUser.objects.filter(email=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError(_('This email is already used by another account.'))
        return email


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model  = CustomUser
        fields = ('username', 'email', 'phone_number', 'role', 'department')
