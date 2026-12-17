# Medicine checker (Django)

    python -m venv .venv
    .venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Open http://127.0.0.1:8000 (search) or /admin (add your own medicines).
Saved medicines are checked first, then openFDA (needs internet).
