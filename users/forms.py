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
        widgets = {
            "date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
