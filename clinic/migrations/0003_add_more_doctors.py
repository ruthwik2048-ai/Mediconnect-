from django.db import migrations, models


def add_more_doctors(apps, schema_editor):
    Doctor = apps.get_model('clinic', 'Doctor')
    doctors = [
        ('Dinesh', 'MD General Medicine'),
        ('Karthik', 'ENT'),
        ('Subaraju', 'Gastroenterologist'),
        ('Vinod', 'Psychiatry'),
    ]
    for name, specialization in doctors:
        doctor, created = Doctor.objects.get_or_create(
            name=name,
            defaults={
                'specialization': specialization,
                'phone': '',
                'available': True,
            },
        )
        if not created and doctor.specialization != specialization:
            doctor.specialization = specialization
            doctor.save(update_fields=['specialization'])


def remove_more_doctors(apps, schema_editor):
    Doctor = apps.get_model('clinic', 'Doctor')
    Doctor.objects.filter(
        name__in=['Dinesh', 'Karthik', 'Subaraju', 'Vinod']
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('clinic', '0002_doctor_specializations'),
    ]

    operations = [
        migrations.AlterField(
            model_name='doctor',
            name='specialization',
            field=models.CharField(
                choices=[
                    ('Gynecology', 'Gynecology'),
                    ('Ophthalmology', 'Ophthalmology'),
                    ('Neuro physician', 'Neuro physician'),
                    ('Dermatology', 'Dermatology'),
                    ('MD General Medicine', 'MD General Medicine'),
                    ('ENT', 'ENT'),
                    ('Gastroenterologist', 'Gastroenterologist'),
                    ('Psychiatry', 'Psychiatry'),
                ],
                max_length=120,
            ),
        ),
        migrations.RunPython(add_more_doctors, remove_more_doctors),
    ]
