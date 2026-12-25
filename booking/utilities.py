from django.db import transaction
from django.db.models import F
from .models import Booking, TimeSlot, Transaction
from users.models import User
from django.utils import timezone

@transaction.atomic
def book_slot(user, slot_id):
  try:
    slot = TimeSlot.objects.select_for_update().get(pk=slot_id)
  except TimeSlot.DoesNotExist:
    return None, "not_found"

  if slot.bookings.filter(user_id=user.pk).exists():
    return None, "already_booked"

  if slot.seat_left <= 0:
    return None, "sold_out"
  
  if slot.start_at <= timezone.now():
    return None, "already_started"

  updated_rows = User.objects.filter(
    pk=user.pk, balance__gte=slot.ticketprice
    ).update(
      balance=F("balance") - slot.ticketprice
      )

  if not updated_rows:
    return None, "insufficient_balance"

  Transaction.objects.create(user=user, description=slot.event.name, change=-slot.ticketprice)

  slot.slot_revenue = F("slot_revenue") + slot.ticketprice
  slot.save(update_fields=["slot_revenue"])


  booking = Booking.objects.create(
    user=user, slot=slot, event=slot.event, price_paid=slot.ticketprice,
  )

  return booking, None
