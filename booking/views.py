from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from django.db import transaction
from users.models import User
from django.utils import timezone
from .utilities import *
from django.contrib import messages
from django.db.models import Max, Min, Q

# Create your views here.

def events_index(request):

    upcoming = Q(slots__start_at__gt=timezone.now())

    events = Event.objects.filter(upcoming).distinct().annotate(
        highest = Max('slots__ticketprice', filter = upcoming),
        lowest = Min('slots__ticketprice', filter = upcoming)
    )

    return render(request, 'eventlist.html', {
        'events' : events,
    })

def eventdetails_view(request, event_id):
        
    event = Event.objects.filter(pk = event_id).first()

    user_booking = event.bookings.filter(user = request.user)

    slots = TimeSlot.objects.filter(event=event, start_at__gt=timezone.now())

    return render(request, 'eventdetails.html', {
        'event': event,
        'user_booking': user_booking,
        'slots': slots,
        
    })

def events_book(request, event_id, slot_id):
    if request.user.is_organizer:
        return redirect('users:login')

    user = request.user
    slot = get_object_or_404(TimeSlot, pk=slot_id, event=event)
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
            messages.error(
                request, "An error has occured while booking!"
            )
            return redirect('booking:eventdetail', event_id = event.pk)

        messages.success(
            request, f"Booking for {event.name} at {slot.start_at} was successful!"
        )

        return redirect('users:home')

    return render(request, 'events_book.html', {
        'event' : event,
        'slot': slot,
        'balance_left': user.balance - slot.ticketprice
    })
