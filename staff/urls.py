from django.urls import path
from . import views

app_name = 'staff'

urlpatterns = [
    # List and directory views
    path('', views.StaffListView.as_view(), name='list'),
    path('directory/', views.staff_directory, name='directory'),
    path('department/<str:department>/', views.staff_by_department, name='by_department'),
    
    # CRUD operations
    path('create/', views.StaffCreateView.as_view(), name='create'),
    path('<int:pk>/', views.StaffDetailView.as_view(), name='detail'),
    path('<int:pk>/update/', views.StaffUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.StaffDeleteView.as_view(), name='delete'),
]