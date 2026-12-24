from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from django.db import transaction
from users.models import User
from django.utils import timezone
from .utilities import *

# Create your views here.

def events_index(request):

    events = Event.objects.filter(slots__start_at__gt=timezone.now()).distinct().only(
        'id',
        'category',
        'name',
        'venue',
    )

    return render(request, 'eventlist.html', {
        'events' : events,
    })

def eventdetails_view(request, event_id):
    if not request.user.is_authenticated:
        return redirect('users:login')
        
    event = Event.objects.filter(pk = event_id).first()

    user_booking = event.bookings.filter(user = request.user)

    slots = TimeSlot.objects.filter(event=event)

    return render(request, 'eventdetails.html', {
        'event': event,
        'user_booking': user_booking,
        'slots': slots,
        
    })

def events_book(request, event_id, slot_id):
    if not request.user.is_authenticated:
        return redirect('users:login')

    user = request.user
    slot = TimeSlot.objects.filter(pk = slot_id).first()
    event = get_object_or_404(Event.objects.select_related("organizer"), pk = event_id)

    
    if request.method == "POST":
        is_already_booked = slot.bookings.filter(user__id = user.id).exists()

        if is_already_booked:
            return render(request, 'events_book.html',{
                'is_already_booked' : True,
                'event' : event,
                'slot' : slot,
            })
        
        if slot.seat_left <= 0:
            return render(request, 'events_book.html', {
                'error_message' : True,
                'event' : event,
                'slot': slot,
            })
        
        if user.balance < slot.ticketprice:
            return render(request, 'events_book.html', {
                'insufficient_balance': True,
                'event' : event,
                'slot': slot,
            })

        booking = book_slot(user, slot_id)
        
        if booking is None:
            return redirect('users:home')

        return redirect('booking:booking_success')

    return render(request, 'events_book.html', {
        'event' : event,
        'slot': slot,
        'balance_left': user.balance - slot.ticketprice
    })

def booking_success(request):
    return render(request, 'booking_success.html')