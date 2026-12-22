from django.db import models
from users.models import User
from django.utils import timezone

# Create your models here.

class Event(models.Model):
    name = models.CharField()

    category = models.CharField(blank=True, default='')

    description = models.CharField(blank=True, default="No description was added.")

    venue = models.CharField()

    datetime = models.DateTimeField(help_text="Please use the following format: YYYY-MM-DD HH:MM:SS",)

    organizer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="organized_events",
    )

    def __str__(self):
        return f"{self.name}"

class TimeSlot(models.Model):
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name='slots'
    )
    start_at = models.DateTimeField()

    ticketprice = models.PositiveIntegerField()

    capacity = models.PositiveIntegerField()

    class Meta:
        ordering = ['start_at']

        constraint = [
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
    slot = models.ForeignKey(
        TimeSlot, on_delete=models.PROTECT, related_name="bookings",
    )
    booked_at = models.DateTimeField(
        auto_now_add=True,
    )
    price_paid = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.user.first_name} booked {self.slot} for {self.slot.event}"
        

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