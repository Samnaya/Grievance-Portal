import re
from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import Complaint

MAX_EVIDENCE_SIZE = 5 * 1024 * 1024  # 5 MB
MAX_VOICE_SIZE    = 10 * 1024 * 1024 # 10 MB


class ComplaintForm(forms.ModelForm):
    class Meta:
        model  = Complaint
        fields = ['location', 'category', 'title', 'description', 'evidence']
        widgets = {
            'title':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': _('Brief title of your complaint')}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': _('Describe the issue in detail…')}),
            'location':    forms.Select(attrs={'class': 'form-select'}),
            'category':    forms.Select(attrs={'class': 'form-select'}),
            'evidence':    forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
        labels = {
            'evidence': _('Evidence Photo (optional, max 5 MB)'),
        }

    def clean_evidence(self):
        evidence = self.cleaned_data.get('evidence')
        if evidence and hasattr(evidence, 'size'):
            if evidence.size > MAX_EVIDENCE_SIZE:
                raise ValidationError(
                    _('File too large. Max 5 MB. You uploaded %(size)s MB.') % {
                        'size': round(evidence.size / (1024 * 1024), 2)
                    }
                )
        return evidence


class OfficialComplaintUpdateForm(forms.ModelForm):
    class Meta:
        model   = Complaint
        fields  = ['status', 'official_remarks']
        widgets = {
            'status':           forms.Select(attrs={'class': 'form-select'}),
            'official_remarks': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': _('Enter remarks, action taken, or reason for rejection…'),
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].choices = [
            ('IN_PROGRESS', _('Legit – In Progress')),
            ('REJECTED',    _('Fake / Invalid')),
            ('RESOLVED',    _('Resolved')),
        ]


class AIOverrideForm(forms.Form):
    ai_verdict = forms.ChoiceField(
        choices=[('PASS', 'Override as PASS'), ('FAIL', 'Override as FAIL'), ('REVIEW', 'Keep as REVIEW')],
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )
    reason = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control form-control-sm', 'rows': 2,
                                     'placeholder': 'Reason for overriding AI verdict…'}),
        required=True,
    )
