from django.urls import path
from users import views
from django.contrib.auth.decorators import login_required

app_name = 'users'

urlpatterns = [
    path('home/', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('', views.homeredirect, name='homeredirect'),
    path('logout/', login_required(views.logout_view), name='logout'),
    path('addmoney/', login_required(views.addmoney), name='addmoney'),
    path('mybookings/', login_required(views.mybookings), name='mybookings'),
    path('addevent/slotcount=<int:slotcount>/', login_required(views.organizer_addevent), name='addevent'),
    path('addevent/', login_required(views.organizer_get_slotcount), name='slotcount'),
    path('organizers/eventdetails/<int:event_id>', login_required(views.organizer_eventdetails), name='eventdetails'),
    path('organizers/eventdetails/<int:event_id>/slotdetails/<int:slot_id>', login_required(views.organizer_slotdetails), name='slotdetails'),
]