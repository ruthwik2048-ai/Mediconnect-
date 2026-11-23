from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AppointmentForm, DoctorForm, PatientForm
from .models import Appointment, Doctor, Notification, Patient


def dashboard(request):
    context = {
        'doctors': Doctor.objects.all(),
        'patients': Patient.objects.all(),
        'appointments': Appointment.objects.select_related(
            'patient', 'doctor'
        ).all(),
        'status_choices': Appointment.Status.choices,
        'unread_notifications': Notification.objects.filter(
            is_read=False
        ).count(),
    }
    return render(request, 'clinic/dashboard.html', context)


def create_record(request, form_class, title, success_message, notification=None):
    form = form_class(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        record = form.save()
        if notification:
            Notification.objects.create(message=notification(record))
        messages.success(request, success_message)
        return redirect('dashboard')
    return render(
        request,
        'clinic/form.html',
        {'form': form, 'title': title},
    )


def add_doctor(request):
    return create_record(
        request,
        DoctorForm,
        'Register a doctor',
        'Doctor registered successfully.',
    )


def register_patient(request):
    return create_record(
        request,
        PatientForm,
        'Register a patient',
        'Patient registered successfully.',
    )


def book_appointment(request):
    return create_record(
        request,
        AppointmentForm,
        'Book an appointment',
        'Appointment requested successfully.',
        lambda appointment: (
            f'Appointment requested with Dr. {appointment.doctor.name} '
            f'for {appointment.appointment_time:%Y-%m-%d %H:%M}. '
            f'Status: {appointment.status}.'
        ),
    )


@require_POST
def update_appointment_status(request, appointment_id):
    appointment = get_object_or_404(
        Appointment.objects.select_related('patient', 'doctor'),
        pk=appointment_id,
    )
    status = request.POST.get('status')
    if status not in Appointment.Status.values:
        messages.error(request, 'Select a valid appointment status.')
        return redirect('dashboard')

    appointment.status = status
    appointment.save(update_fields=['status'])
    Notification.objects.create(
        message=(
            f'Appointment #{appointment.pk} for {appointment.patient.name} '
            f'with Dr. {appointment.doctor.name} is now {status}.'
        )
    )
    messages.success(request, 'Appointment status updated.')
    return redirect('dashboard')


def notification_list(request):
    notifications = Notification.objects.all()
    return render(
        request,
        'clinic/notifications.html',
        {'notifications': notifications},
    )


@require_POST
def mark_notifications_read(request):
    Notification.objects.filter(is_read=False).update(is_read=True)
    return redirect('notifications')
