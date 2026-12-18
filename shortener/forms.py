from django import forms

from .models import ShortURL


class ShortURLForm(forms.ModelForm):
    class Meta:
        model = ShortURL
        fields = ['original_url']
        labels = {'original_url': 'Long URL'}
        widgets = {
            'original_url': forms.URLInput(attrs={
                'placeholder': 'https://example.com/a/very/long/link',
                'autofocus': True,
            }),
        }
