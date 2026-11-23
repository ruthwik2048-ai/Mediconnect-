from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('doctors/new/', views.add_doctor, name='add_doctor'),
    path('patients/new/', views.register_patient, name='register_patient'),
    path('appointments/new/', views.book_appointment, name='book_appointment'),
    path(
        'appointments/<int:appointment_id>/status/',
        views.update_appointment_status,
        name='update_appointment_status',
    ),
    path('notifications/', views.notification_list, name='notifications'),
    path(
        'notifications/read/',
        views.mark_notifications_read,
        name='mark_notifications_read',
    ),
]
