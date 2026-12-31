# MyStore: Simple E-commerce Store

Django backend with an HTML, CSS and JavaScript frontend and a SQLite database.

## Features
- Product listing with search, and product detail pages
- Shopping cart
- User registration, login and logout
- Cash-on-delivery order processing with stock checks and order history
- Admin panel to manage products and order status

## Run it
Needs Python 3.12 or newer.

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed           # sample products
python manage.py createsuperuser  # optional, for /admin/
python manage.py runserver
```

Open http://127.0.0.1:8000/

A new secret key is generated on each start unless `DJANGO_SECRET_KEY` is set, so restarting logs users out.

## Tests
```bash
python manage.py test
```
