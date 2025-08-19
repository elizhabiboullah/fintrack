from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import UserProfile


User = get_user_model()


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    display_name = forms.CharField(required=False, max_length=150)
    currency = forms.ChoiceField(choices=UserProfile.CURRENCY_CHOICES, initial='USD')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2", "display_name", "currency")

    def save(self, commit=True):
        user = super().save(commit=True)
        profile = user.profile
        profile.display_name = self.cleaned_data.get('display_name') or ''
        profile.currency = self.cleaned_data.get('currency') or 'USD'
        profile.save()
        user.email = self.cleaned_data['email']
        user.save(update_fields=['email'])
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ("display_name", "currency")
