from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Doctor(models.Model):
    class Specialization(models.TextChoices):
        GYNECOLOGY = 'Gynecology', 'Gynecology'
        OPHTHALMOLOGY = 'Ophthalmology', 'Ophthalmology'
        NEUROLOGY = 'Neuro physician', 'Neuro physician'
        DERMATOLOGY = 'Dermatology', 'Dermatology'
        GENERAL_MEDICINE = 'MD General Medicine', 'MD General Medicine'
        ENT = 'ENT', 'ENT'
        GASTROENTEROLOGY = 'Gastroenterologist', 'Gastroenterologist'
        PSYCHIATRY = 'Psychiatry', 'Psychiatry'

    name = models.CharField(max_length=120)
    specialization = models.CharField(
        max_length=120,
        choices=Specialization.choices,
    )
    phone = models.CharField(max_length=30)
    available = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.specialization})'


class Patient(models.Model):
    name = models.CharField(max_length=120)
    age = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(120)]
    )
    phone = models.CharField(max_length=30)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        CONFIRMED = 'Confirmed', 'Confirmed'
        COMPLETED = 'Completed', 'Completed'
        CANCELLED = 'Cancelled', 'Cancelled'

    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='appointments'
    )
    doctor = models.ForeignKey(
        Doctor, on_delete=models.CASCADE, related_name='appointments'
    )
    appointment_time = models.DateTimeField()
    reason = models.TextField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )

    class Meta:
        ordering = ['appointment_time']

    def __str__(self):
        return f'{self.patient} with {self.doctor} at {self.appointment_time}'


class Notification(models.Model):
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.message
