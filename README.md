# Clavstore

A Django storefront built as a learning project: product categories, detail pages, a session shopping cart, account registration and verification, shipping forms, and order history. The public edition is intentionally local-only; checkout records a **simulated** order and never authorizes or collects payment.

## Run locally

Python 3.12 is recommended.

~~~sh
python -m venv .venv
# Activate .venv for your shell.
pip install -r requirements.txt
python -c "import secrets; print(secrets.token_urlsafe(48))"
~~~

Copy `.env.example` to `.env`, replace the secret placeholder with the generated value, and keep the file private. Then:

~~~sh
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
~~~

Open http://127.0.0.1:8000. The seed command creates three fictional catalog products, not users, payment records, or old order data. Use the admin interface to manage your own local catalog if desired.

## Verify

With the local environment configured:

~~~sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
~~~

The suite covers catalog rendering, cart mutations and validation, email verification, order ownership, server-calculated checkout totals, and transaction rollback.

## Scope

Django, SQLite, Bootstrap, crispy forms, and a session-backed cart. Account emails print verification/reset links to the local development console. The historical PayPal and Monday.com integrations, deployment secrets, product photos, customer records, databases and logs have been excluded from this standalone demo. The page uses Bootstrap and jQuery CDN assets. This is not a production store; use fictional customer details only.
