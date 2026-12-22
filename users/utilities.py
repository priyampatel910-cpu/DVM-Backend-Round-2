from django.db import transaction
from booking.models import Booking, TimeSlot, Transaction

@transaction.atomic

def book_slot(user, slot_id):
    
    slot = TimeSlot.objects.select_for_update().get(pk = slot_id)

    Transaction.objects.create(user=user, description=slot.event.name, change = -slot.ticketprice)

    User.objects.filter(pk=user.pk, balance__gte=slot.ticketprice).update(balance=F("balance") - slot.ticketprice)

    slot.update(revenue = F("revenue") + slot.ticketprice)

    Booking.objects.create(user = user, slot =slot, price_paid = slot.ticketprice)