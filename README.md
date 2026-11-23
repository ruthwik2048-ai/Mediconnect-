# MediConnect

MediConnect includes a Django web application for managing doctors, patients,
appointments, and notifications. The original `MediConnect.py` command-line
program remains available separately.

## Run locally

Install the requirements and initialize the database:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/. The Django admin is available at
http://127.0.0.1:8000/admin/.

For deployment, set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, and
`DJANGO_ALLOWED_HOSTS` to deployment-specific values. The default secret key
and host configuration are intended only for local development.
