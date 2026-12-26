from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.forms import inlineformset_factory
from .forms import *
from booking.models import *
from .models import User
from django.db.models import F, Max, Min, Count
from django.db import transaction
from django.contrib import messages

def login_view(request):
    if request.user.is_authenticated:
        return redirect('users:home')

    if request.method =="POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username = username, password = password)

        if user is not None:
            login(request, user)
            return redirect('users:home')

        else:
            return render(request, 'users/login.html', {
                'message' : 'Invalid credential(s)'
            })

    return render(request, 'users/login.html')

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('users:home')

    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend = 'django.contrib.auth.backends.ModelBackend')
            return redirect('users:home')

        else:
            return render(request, 'users/signup.html', {
                'error_msg' : 'Invalid Details! Try again.',
                'form' : form,
            })
        
    else:
        form = CustomUserCreationForm()

    return render(request, 'users/signup.html', {
        'form' : form,
    })

def home(request):
    if request.user.is_authenticated:
        if request.user.is_organizer:
            organizer_events = request.user.organized_events.only(
                'name',
                'category'
            )
            return render(request, 'organizers/homepage.html', {
                'events' : organizer_events,
            })

        else:
            return render(request, 'users/user_homepage.html', {

        })
    else:
        return render(request, 'users/homepage.html')

def homeredirect(request):
    return redirect('users:home')

def logout_view(request):
    logout(request)
    return redirect('users:home')

def addmoney(request):
    form = AddMoneyForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        added_balance = form.cleaned_data['added_balance']        

        with transaction.atomic():
            User.objects.filter(pk=request.user.pk).update(balance = F('balance') + added_balance)    

            Transaction.objects.create(
                user=request.user,
                description="Added to wallet",
                change=added_balance,
            )

        messages.success(
            request, f"Rs. {added_balance} were added to your wallet successfully!"
        )

        return redirect('users:home')

    return render(request, 'users/addmoney.html')


def mybookings(request):
    transactions = Transaction.objects.filter(user=request.user).only(
        'transaction_at',
        'description',
        'change'
    )
    bookings = Booking.objects.filter(user=request.user).select_related('slot')

    upcoming_bookings = bookings.filter(
        slot__start_at__gte=timezone.now()
    ).order_by('slot__start_at')

    past_bookings = bookings.filter(
        slot__start_at__lte=timezone.now()
    ).order_by('slot__start_at')

    return render(request, 'users/viewbookings.html', {
        'transactions' : transactions,
        'upcoming_bookings' : upcoming_bookings,
        'past_bookings' : past_bookings,
    })

def organizer_get_slotcount(request):
    if not request.user.is_organizer:
        return redirect('users:home')

    if request.method == "POST":
        count_form = SlotCountForm(request.POST)

        if not count_form.is_valid():
            return render(request, 'organizers/slotcount.html', {
                'error_msg': 'Enter a valid slot count',
            })
        
        count = int(count_form.cleaned_data['slots'])

        return redirect('users:addevent', slotcount=count)

    count_form = SlotCountForm()
    return render(request, 'organizers/slotcount.html', {
        'count_form': count_form,
    })

def organizer_addevent(request, slotcount):
    if not request.user.is_organizer:
        return redirect('users:home')

    SlotFormSet = inlineformset_factory(
        Event, TimeSlot,
        fields = ['start_at', 'ticketprice', 'capacity'],
        min_num=1, validate_min=True,
        extra = slotcount - 1,
        widgets = {
            'start_at': forms.DateTimeInput(
                attrs = {
                    'type': 'datetime-local'
                },
                format = '%Y-%m-%dT%H:%M'
            )
        }
    )

    form = EventCreateForm(request.POST or None, instance=Event(organizer=request.user))

    slot_formset = SlotFormSet(request.POST or None)

    if request.method == "POST" and form.is_valid() and slot_formset.is_valid():
                
        event = form.save()
        slot_formset.instance = event
        slot_formset.save()
        
        return redirect('users:home')
                
    else:
        return render(request, 'organizers/addevent.html', {
            'form' : form,
            'formset': slot_formset,
            'error_msg' : 'Invalid details. Try again',
        })

    return render(request, 'organizers/addevent.html',{
        'form' : form,
        'formset': slot_formset,
    })

def organizer_eventdetails(request, event_id):
    if not request.user.is_organizer:
        return redirect('users:home')

    event = get_object_or_404(Event, id=event_id, organizer = request.user)

    slots = event.slots.annotate(booked=Count('bookings'))

    revenue = 0
    sold_tickets = 0

    for slot in slots:
        sold_tickets += slot.bookings.count()
        revenue = revenue + slot.slot_revenue

    extreme = event.slots.aggregate(
        max_price=Max('ticketprice'),
        min_price=Min('ticketprice'),
        )


    return render(request, 'organizers/eventdetails.html', {
        'event' : event,
        'revenue' : revenue,
        'slots': slots,
        'sold_tickets': sold_tickets,
        'highest': int(extreme['max_price']),
        'lowest': int(extreme['min_price']),
    })

def organizer_slotdetails(request, event_id, slot_id):
    if not request.user.is_organizer:
        return redirect('users:home')

    if not Event.objects.filter(pk = event_id, organizer=request.user).exists():
        return redirect('users:home')

    event = get_object_or_404(Event, pk=event_id, organizer = request.user)

    slot = get_object_or_404(TimeSlot, pk=slot_id, event=event)

    return render(request, 'organizers/slotdetails.html', {
        'slot': slot,
        'event': event,
        "bookings": slot.bookings.select_related("user").order_by("booked_at"),
    })