from django.contrib import admin
from .models import *

# Register your models here.

class BookingAdmin(admin.ModelAdmin):
    model = Booking
    list_display = ['user__username', 'slot__event__name', 'booked_at']
    list_select_related = ['user', 'slot']

class TransactionAdmin(admin.ModelAdmin):
    model = Transaction
    list_display = ['user__username', 'description', 'transaction_at']
    list_select_related = ['user']

class EventAdmin(admin.ModelAdmin):
    model = Event
    list_display = ['name', 'organizer__first_name',]


admin.site.register(Event, EventAdmin)
admin.site.register(Booking, BookingAdmin)
admin.site.register(Transaction, TransactionAdmin)
admin.site.register(TimeSlot)