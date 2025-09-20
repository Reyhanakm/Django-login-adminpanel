
from django import forms
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate
from .models import CustomUser

class AdminUserForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['email', 'first_name', 'last_name', 'is_active', 'is_admin']

class CustomUserCreationForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput,
        error_messages={
            'required': 'Password is required.'
        }
    )
    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput,
        error_messages={
            'required': 'Please confirm your password.'
        }
    )

    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name')
        error_messages = {
            'email': {
                'required': 'Email is required.',
            },
            'first_name': {
                'required': 'First name is required.',
            },
            'last_name': {
                'required': 'Last name is required.',
            }
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email,is_active=True).exists():
            raise forms.ValidationError("This email is already in use. Please use a different email.")
        return email

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("The two password fields didn’t match.")
        return password2

    def _post_clean(self):
        super()._post_clean()
        password = self.cleaned_data.get('password1')
        if password:
            self.instance.password = password
            try:
                validate_password(password,self.instance)
            except forms.ValidationError as error:
                self.add_error('password1', error)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user



class CustomLoginForm(AuthenticationForm):
    username = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email'
        }),
        error_messages={
            'required': 'Please enter your email address.'
        }
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password'
        }),
        error_messages={
            'required': 'Password is required.'
        }
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove default "This field is required." auto-messages
        self.fields['username'].label = 'Email'

    def clean(self):
        super().clean()
        email = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')

        if email and password:
            # Normalize email
            email = CustomUser.objects.normalize_email(email)
            self.cleaned_data['username'] = email  # Ensure normalized email is used

            user = authenticate(self.request, username=email, password=password)
            if user is None:
                # Check if user exists but password is wrong
                try:
                    existing_user = CustomUser.objects.get(email=email)
                    if not existing_user.is_active:
                        raise forms.ValidationError('This account is inactive.')
                    else:
                        raise forms.ValidationError('Invalid email or password.')
                except CustomUser.DoesNotExist:
                    raise forms.ValidationError('Invalid email or password.')
            elif not user.is_active:
                raise forms.ValidationError('This account is inactive.')

        return self.cleaned_data
 


class UserUpdationForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name')
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter email'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter first name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter last name'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make all fields optional
        self.fields['email'].required = False
        self.fields['first_name'].required = False
        self.fields['last_name'].required = False

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:  # Only validate if email is provided
            if CustomUser.objects.filter(email=email).exclude(id=self.instance.id).exists():
                raise forms.ValidationError("This email is already in use. Please use a different email.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        # If email is empty, retain the instance's current email
        if not cleaned_data.get('email'):
            cleaned_data['email'] = self.instance.email
        return cleaned_data