from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        help_text='Obrigatório. Digite um endereço de e-mail válido.'
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')