from django import forms
from django.utils import timezone

from .models import Appointment, Doctor, Patient


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'specialization', 'phone']


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'age', 'phone']


class AppointmentForm(forms.ModelForm):
    appointment_time = forms.DateTimeField(
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
    )

    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'appointment_time', 'reason']
        widgets = {
            'reason': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = Doctor.objects.filter(available=True)

    def clean_appointment_time(self):
        appointment_time = self.cleaned_data['appointment_time']
        if appointment_time <= timezone.now():
            raise forms.ValidationError('Appointment must be in the future.')
        return appointment_time

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        appointment_time = cleaned_data.get('appointment_time')

        if doctor and appointment_time:
            has_conflict = Appointment.objects.filter(
                doctor=doctor,
                appointment_time=appointment_time,
                status__in=[
                    Appointment.Status.PENDING,
                    Appointment.Status.CONFIRMED,
                ],
            ).exists()
            if has_conflict:
                raise forms.ValidationError(
                    'Doctor already has an appointment at that time.'
                )
        return cleaned_data
