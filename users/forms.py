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
            "datetime",
            "ticketprice",
            "available_slots"
        ]

        labels = {
            'datetime': 'Date and time',
            'ticketprice': 'Ticket price (in Rs.)',
        }

        widgets = {
            "datetime": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }


class SlotCountForm(forms.Form):
    slot = forms.IntegerField(
        min_value=1, max_value=20, label="How many slots? (Enter 1 if event is not slot based.)"
    )