from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class SignInForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'autofocus': True}))

class AddCityForm(forms.Form):
    city_name = forms.CharField(label='City Name', max_length=120)


class AddCoordinatesForm(forms.Form):
    latitude = forms.DecimalField(min_value=-90, max_value=90, decimal_places=6)
    longitude = forms.DecimalField(min_value=-180, max_value=180, decimal_places=6)
