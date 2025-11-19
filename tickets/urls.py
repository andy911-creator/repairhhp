from django.urls import path
from . import views

app_name = 'tickets'

urlpatterns = [
    path('', views.ticket_list, name='list'),
    path('<int:pk>/', views.ticket_detail, name='detail'),
    path('check-deadlines/', views.check_ticket_deadlines, name='check_ticket_deadlines'),
    path('<int:ticket_id>/start/', views.start_ticket_work, name='ticket_start'),
    path('<int:ticket_id>/complete/', views.complete_ticket, name='ticket_complete'),
]
