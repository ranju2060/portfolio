from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User

class RegisterForm(UserCreationForm):
    username = forms.CharField(
        label="Username",  # <-- comma fixed here
        max_length=150,
        help_text='',  
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter username',
            'autocomplete': 'off',
        })
    )
    password1 = forms.CharField(
        label="Password",
        help_text='',  
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter password',
            'autocomplete': 'new-password',
        })
    )
    password2 = forms.CharField(
        label="Confirm Password",
        help_text='',  
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm password',
            'autocomplete': 'new-password',
        })
    )

    class Meta:
        model = User
        fields = ['username', 'password1', 'password2']

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Username",
        widget=forms.TextInput(attrs={
            'autofocus': True,
            'placeholder': 'Enter username',
            'autocomplete': 'off', 
            'value': '',   
        })
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter password',
            'autocomplete': 'new-password', 
            'value': '', 
        })
    )
