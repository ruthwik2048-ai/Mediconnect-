from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from .models import Appointment, Doctor, Notification, Patient

admin.site.site_header = 'MEDICONNECT'
admin.site.site_title = 'MEDICONNECT'
admin.site.index_title = 'MEDICONNECT'
admin.site.unregister([get_user_model(), Group])
admin.site.register([Doctor, Patient, Appointment, Notification])
