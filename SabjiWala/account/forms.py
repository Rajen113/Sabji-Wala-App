import base64
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.files.base import ContentFile
from .models import CustomUser

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomerRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('full_name', 'email', 'phone', 'age', 'password1', 'password2')
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'password1': forms.PasswordInput(attrs={'class': 'form-control'}),
            'password2': forms.PasswordInput(attrs={'class': 'form-control'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'customer'
        if commit:
            user.save()
        return user


class SellerRegistrationForm(UserCreationForm):
    government_id = forms.FileField(required=True)
    profile_photo = forms.ImageField(required=True)
    # Hidden input from JS camera capture (Base64 string ayega)
    live_selfie = forms.CharField(widget=forms.HiddenInput(), required=False)

    class Meta:
        model = CustomUser
        fields = (
            'full_name',
            'email',
            'phone',
            'government_id',
            'profile_photo',
            'live_selfie',
            'password1',
            'password2'
        )

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        phone = cleaned_data.get('phone')

        if not email or not phone:
            return cleaned_data

        existing_by_email = CustomUser.objects.filter(email__iexact=email).first()
        existing_by_phone = CustomUser.objects.filter(phone=phone).first()

        if existing_by_email and existing_by_phone and existing_by_email.pk != existing_by_phone.pk:
            raise forms.ValidationError("Email and phone belong to different accounts.")

        existing = existing_by_email or existing_by_phone
        if existing:
            if existing.user_type != 'customer':
                raise forms.ValidationError("An account already exists with these details.")
            # Reuse the customer account to create a seller profile.
            self._existing_customer = existing
            self._upgraded_from_customer = True

        return cleaned_data

    def _post_clean(self):
        # Ensure model uniqueness validation treats this as an update when
        # upgrading an existing customer to seller.
        if getattr(self, '_existing_customer', None):
            self.instance = self._existing_customer
        super()._post_clean()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'seller'
        user.is_verified = False  # seller needs verification

        # Ensure the customer account updates to seller with latest details.
        user.full_name = self.cleaned_data.get('full_name')
        user.email = self.cleaned_data.get('email')
        user.phone = self.cleaned_data.get('phone')

        password = self.cleaned_data.get('password1')
        if password:
            user.set_password(password)

        # Handle live selfie (Base64 → Image file)
        live_selfie_data = self.cleaned_data.get("live_selfie")
        if live_selfie_data:
            format, imgstr = live_selfie_data.split(';base64,')
            ext = format.split('/')[-1]  # e.g. png / jpg
            user.live_selfie.save(
                f"selfie.{ext}",
                ContentFile(base64.b64decode(imgstr)),
                save=False
            )

        if commit:
            user.save()
        return user



class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    
    
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['full_name', 'phone', 'age', 'profile_photo']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
        }
