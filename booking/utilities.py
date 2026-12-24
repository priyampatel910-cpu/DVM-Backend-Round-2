from django.db import transaction
from .models import Booking, TimeSlot, Transaction
from users.models import User

@transaction.atomic

def book_slot(user, slot_id):

    if not TimeSlot.objects.filter(pk = slot_id).exists():
        return None
    
    slot = TimeSlot.objects.select_for_update().get(pk = slot_id)


    Transaction.objects.create(user=user, description=slot.event.name, change = -slot.ticketprice)

    User.objects.filter(pk=user.pk, balance__gte=slot.ticketprice).update(balance=F("balance") - slot.ticketprice)

    slot.update(revenue = F("revenue") + slot.ticketprice)

    return Booking.objects.create(user = user, slot = slot, event = slot.event, price_paid = slot.ticketprice, )