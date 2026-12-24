from django.urls import path
from . import views

app_name = 'booking'

urlpatterns = [
    path('', views.events_index, name="events_index"),
    path('event/<int:event_id>/book/slot/<int:slot_id>/', views.events_book, name='events_book'),
    path('event/<int:event_id>/',views.eventdetails_view, name="eventdetails"),
    path('book/successpage/', views.booking_success, name="booking_success"),
]