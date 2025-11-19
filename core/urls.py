from django.urls import path
from . import views
from .views import (
    DocumentListView,
    DocumentUploadView,
    download_document,
    export_tickets_to_excel,
    export_tickets_to_pdf,
    generate_job_card,
    generate_ticket_pdf,
    ticket_detail,
)

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('tickets/', views.tickets_list, name='tickets_list'),
    path('documents/', DocumentListView.as_view(), name='document_list'),
    path('documents/upload/', DocumentUploadView.as_view(), name='document_upload'),
    path('documents/<int:pk>/download/', download_document, name='document_download'),
    path('export/tickets/excel/', export_tickets_to_excel, name='export_tickets_excel'),
    path('export/tickets/pdf/', export_tickets_to_pdf, name='export_tickets_pdf'),
    path('jobcard/<int:ticket_id>/pdf/', generate_job_card, name='generate_jobcard'),
    path('tickets/<int:ticket_id>/', ticket_detail, name='ticket_detail'),
    path('tickets/<int:ticket_id>/download/', generate_ticket_pdf, name='ticket_download'),
]