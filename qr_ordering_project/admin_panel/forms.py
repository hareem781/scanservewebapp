from django import forms
from django.contrib.auth.models import User
from core.models import Restaurant

class RestaurantForm(forms.ModelForm):
    # Add user selection for manual restaurant creation
    user = forms.ModelChoiceField(
        queryset=User.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    class Meta:
        model = Restaurant
        fields = ['user', 'name', 'description', 'address', 'logo']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter restaurant name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional description'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Business address'}),
            'logo': forms.FileInput(attrs={'class': 'form-control'}),
        }

class ThemeForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = ['primary_color', 'secondary_color', 'accent_color']
        
    def clean_primary_color(self):
        color = self.cleaned_data.get('primary_color')
        if not color.startswith('#') or len(color) != 7:
            raise forms.ValidationError("Invalid hex color format (e.g., #FFFFFF)")
        return color

    def clean_secondary_color(self):
        color = self.cleaned_data.get('secondary_color')
        if not color.startswith('#') or len(color) != 7:
            raise forms.ValidationError("Invalid hex color format (e.g., #FFFFFF)")
        return color

    def clean_accent_color(self):
        color = self.cleaned_data.get('accent_color')
        if not color.startswith('#') or len(color) != 7:
            raise forms.ValidationError("Invalid hex color format (e.g., #FFFFFF)")
        return color

