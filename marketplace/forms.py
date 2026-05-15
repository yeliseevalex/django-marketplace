from django import forms
from django.contrib.auth.models import User

from django.contrib.auth.forms import UserCreationForm

from .models import (
    Product,
    Comment,
    Profile
)

class RegisterForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User

        fields = [
            'username',
            'email',
            'password1',
            'password2',
        ]

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product

        fields = '__all__'

        exclude = [
            'owner',
            'likes'
        ]

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment

        fields = ['text']

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'avatar',
            'bio'
        ]