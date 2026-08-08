from django.urls import path

from . import views

urlpatterns = [
    # Patient
    path('patient/dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('patient/request/', views.request_test, name='request_test'),
    path('patient/request/<int:pk>/', views.request_detail, name='request_detail'),
    # Lab staff
    path('lab/dashboard/', views.lab_dashboard, name='lab_dashboard'),
    path('lab/request/<int:pk>/advance/', views.advance_status, name='advance_status'),
]
