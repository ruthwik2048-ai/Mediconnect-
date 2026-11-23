from django.db import migrations, models


def add_initial_doctors(apps, schema_editor):
    Doctor = apps.get_model('clinic', 'Doctor')
    doctors = [
        ('Rajesh', 'Gynecology'),
        ('Suresh', 'Ophthalmology'),
        ('Seetha', 'Neuro physician'),
        ('Lakshmi', 'Dermatology'),
    ]
    for name, specialization in doctors:
        Doctor.objects.update_or_create(
            name=name,
            defaults={
                'specialization': specialization,
                'phone': '',
                'available': True,
            },
        )


def remove_initial_doctors(apps, schema_editor):
    Doctor = apps.get_model('clinic', 'Doctor')
    Doctor.objects.filter(
        name__in=['Rajesh', 'Suresh', 'Seetha', 'Lakshmi']
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('clinic', '0001_initial'),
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
                ],
                max_length=120,
            ),
        ),
        migrations.RunPython(add_initial_doctors, remove_initial_doctors),
    ]
