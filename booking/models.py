from django.db import models
from users.models import User
from django.utils import timezone

# Create your models here.

class Event(models.Model):
    name = models.CharField()

    category = models.CharField(blank=True, default='')

    description = models.CharField(blank=True, default="No description was added.")

    venue = models.CharField()

    organizer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="organized_events",
    )

    def __str__(self):
        return f"{self.name}"

    @property
    def next_slot(self):
        return self.slots.filter(start_at__gt=timezone.now()).first()

    @property
    def upcoming_slots_number(self):
        return self.slots.filter(start_at__gt=timezone.now()).count()

class TimeSlot(models.Model):
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name='slots'
    )
    start_at = models.DateTimeField()

    ticketprice = models.PositiveIntegerField()

    capacity = models.PositiveIntegerField()

    slot_revenue = models.PositiveIntegerField(default = 0)

    class Meta:
        ordering = ['start_at']

        constraints = [
            models.UniqueConstraint(
                fields=['event', 'start_at'],
                name = "unique_slot_per_event",
            )
        ]

    @property
    def seat_left(self):
        return self.capacity - self.bookings.count()

    def __str__(self):
        return f"{self.event.name}, {timezone.localtime(self.start_at)}"


class Booking(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="bookings",
    )
    event =  models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="bookings", default=None,
    )
    slot = models.ForeignKey(
        TimeSlot, on_delete=models.PROTECT, related_name="bookings",
    )
    booked_at = models.DateTimeField(
        auto_now_add=True,
    )
    price_paid = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.user.first_name} booked {self.slot} for {self.slot.event}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'event'],
                name='one ticket per event',
            )
        ]


class Transaction(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="transaction",
    )
    description  =  models.CharField()
    change = models.IntegerField(
        default=0,
    )
    transaction_at = models.DateTimeField(
        default=timezone.now,
    )

    def __str__(self):
        return f"{self.user.first_name}'s account balance change: {self.change} at {self.transaction_at}"

    @property

    def transaction_type(self):
        if self.change > 0:
            return "credit"

        else:
            return 'debit'