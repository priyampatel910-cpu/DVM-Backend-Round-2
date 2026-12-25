from django.contrib.auth.forms import UserCreationForm, AdminUserCreationForm, UserChangeForm
from .models import User
from booking.models import Event
from django import forms

class CustomAdminUserCreationForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = (
            'username',
            'balance'
        )

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email',)

class CustomUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = (
            'first_name',
            'last_name',
            'email',
        )

class EventCreateForm(forms.ModelForm):
    class Meta():
        model = Event
        fields = [
            "name",
            "category",
            "description",
            "venue",
        ]


class SlotCountForm(forms.Form):
    slots = forms.IntegerField(
        min_value=1, max_value=20, label="How many slots? (Enter 1 if event is not slot based.)"
    )

class AddMoneyForm(forms.Form):
    added_balance = forms.IntegerField(
        min_value=1, max_value=100000, label="Amount",
    )