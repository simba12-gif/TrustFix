# TrustFix

TrustFix is a Flask-based local service marketplace built for a Mysore-area use case. The project includes customer, provider, and admin workflows with MySQL-backed user authentication, service discovery, booking management, reviews, complaints, payments, and provider reliability scoring.

## Features

- User signup/login for Customer, Provider, and Admin roles
- Service browsing and booking
- Provider availability and smart booking matching
- Reviews, complaints, and performance reporting
- Admin dashboards for user, provider, booking, review, and complaint management
- Persistent MySQL database with seeded areas and sample data
- Static frontend pages in HTML/CSS with JavaScript integration

## Repository structure

- `app.py` - Flask application and API backend
- `db_config.py` - MySQL connection configuration
- `trustfix_db.sql` - Main database schema and seed data
- `run_migration.py` - Applies `migrate_availability.sql` migrations
- `create_admin.py` - Creates or reports admin credentials
- `test_login.py`, `test_availability.py` - Simple API smoke tests
- `index.html`, `signup.html`, `login.html`, `browse.html`, `customer-dashboard.html`, `provider-dashboard.html`, `admin-dashboard.html`, `design-system.html` - Static frontend pages
- `js/` - frontend JavaScript logic
- `styles.css` - shared styling

## Tech stack

- Python 3
- Flask
- Flask-CORS
- MySQL / MariaDB
- HTML, CSS, JavaScript

## Prerequisites

- Python 3.x
- MySQL server installed and running
- `mysql-connector-python` package

## Setup

1. Install Python dependencies:

```powershell
python -m pip install flask flask-cors mysql-connector-python
```

2. Configure MySQL credentials in `db_config.py`.

3. Create the database schema and seed data:

```powershell
mysql -u root -p < trustfix_db.sql
```

4. Optionally apply migration SQL:

```powershell
python run_migration.py
```

5. Create the admin account if needed:

```powershell
python create_admin.py
```

## Run the app

Start the Flask backend:

```powershell
python app.py
```

### Frontend pages

With the backend running, open any of these pages in your browser:

- `http://localhost:5000/index.html` - landing page and service discovery
- `http://localhost:5000/login.html` - login for Customer, Provider, or Admin
- `http://localhost:5000/signup.html` - registration page
- `http://localhost:5000/browse.html` - provider/service browsing
- `http://localhost:5000/customer-dashboard.html` - customer dashboard
- `http://localhost:5000/provider-dashboard.html` - provider dashboard
- `http://localhost:5000/admin-dashboard.html` - admin dashboard

> The Flask app serves static HTML files directly from the project root, so no additional frontend server is needed.

## Default admin credentials

The seeded admin account is:

- Email: `admin@trustfix.com`
- Password: `admin123`

If `create_admin.py` is run and no admin exists, it creates an admin with:

- Email: `admin@trustfix.com`
- Password: `Admin@123`

## Important notes

- `db_config.py` currently uses hardcoded MySQL credentials. Update this file before deploying.
- Passwords are stored in plaintext in the current implementation, which is appropriate only for local development or testing.
- The app uses the static root folder configuration from Flask, so static HTML pages are served directly from the project root.

## API overview

Some core endpoints:

- `GET /api/health` - health check
- `GET /api/init-check` - database connectivity check
- `GET /api/areas` - list supported areas
- `POST /api/signup` - create user account
- `POST /api/login` - authenticate user
- `GET /api/providers` - list approved providers
- `POST /api/bookings` - create booking
- `GET /api/bookings/customer/<id>` - customer bookings
- `GET /api/bookings/provider/<id>` - provider bookings
- `POST /api/reviews` - submit review
- `POST /api/complaints` - submit complaint
- `GET /api/admin/stats` - admin analytics

## Testing

Run the smoke tests after the app is running:

```powershell
python test_login.py
python test_availability.py
```

## Additional scripts

- `seed_db.py`, `seed_data.py` - data seeding helpers
- `create_users.py` - bulk user creation helper
- `clear_db.py` - database cleanup utility
- `check_schema.py`, `update_schema.py` - schema verification and migration helpers

## License

This repository does not specify a license. Add one if you plan to share or publish the project.
