import re

from django import forms

from .models import MemberProfile


class MemberProfileForm(forms.ModelForm):
    """Form allowing authenticated members to update basic contact details."""

    class Meta:
        model = MemberProfile
        fields = ['phone', 'emergency_contact']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. (555) 123-4567'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Name & phone number'}),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if phone and not re.match(r'^[\d\s\-\+\(\)]{7,20}$', phone):
            raise forms.ValidationError('Please enter a valid phone number.')
        return phone
