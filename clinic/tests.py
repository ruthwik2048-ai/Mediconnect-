from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Appointment, Doctor, Notification, Patient


class ClinicWorkflowTests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create(
            name='Avery Doctor',
            specialization='Cardiology',
            phone='555-0101',
        )
        self.patient = Patient.objects.create(
            name='Jordan Patient',
            age=30,
            phone='555-0102',
        )
        self.appointment_time = (timezone.now() + timedelta(days=1)).replace(
            second=0, microsecond=0
        )

    def test_dashboard_loads(self):
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Avery Doctor')

    def test_booking_creates_appointment_and_notification(self):
        response = self.client.post(
            reverse('book_appointment'),
            {
                'patient': self.patient.pk,
                'doctor': self.doctor.pk,
                'appointment_time': self.appointment_time.strftime(
                    '%Y-%m-%dT%H:%M'
                ),
                'reason': 'Annual checkup',
            },
        )

        self.assertRedirects(response, reverse('dashboard'))
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertEqual(Notification.objects.count(), 1)

    def test_booking_rejects_doctor_time_conflict(self):
        Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_time=self.appointment_time,
            reason='Existing appointment',
        )
        response = self.client.post(
            reverse('book_appointment'),
            {
                'patient': self.patient.pk,
                'doctor': self.doctor.pk,
                'appointment_time': self.appointment_time.strftime(
                    '%Y-%m-%dT%H:%M'
                ),
                'reason': 'Conflicting appointment',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, 'Doctor already has an appointment at that time.'
        )
        self.assertEqual(Appointment.objects.count(), 1)

    def test_status_change_creates_notification(self):
        appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_time=self.appointment_time,
            reason='Annual checkup',
        )

        response = self.client.post(
            reverse(
                'update_appointment_status',
                args=[appointment.pk],
            ),
            {'status': Appointment.Status.CONFIRMED},
        )

        self.assertRedirects(response, reverse('dashboard'))
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.Status.CONFIRMED)
        self.assertEqual(Notification.objects.count(), 1)
