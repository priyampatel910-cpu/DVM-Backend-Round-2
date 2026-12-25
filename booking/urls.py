from django.urls import path
from . import views
from django.contrib.auth.decorators import login_required

app_name = 'booking'

urlpatterns = [
    path('', views.events_index, name="events_index"),
    path('event/<int:event_id>/book/slot/<int:slot_id>/', login_required(views.events_book), name='events_book'),
    path('event/<int:event_id>/',login_required(views.eventdetails_view), name="eventdetails"),
]