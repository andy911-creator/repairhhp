from django.urls import path
from . import views

app_name = 'search'

urlpatterns = [
    path('', views.global_search, name='global_search'),      # full results page
    path('quick/', views.quick_search, name='quick_search'),  # quick AJAX JSON endpoint
]