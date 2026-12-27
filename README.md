# CrossFitParkHill

CrossFitParkHill is a Django gym management web application initialized with SQLite, Django Templates, Django Forms, Django ORM, HTML, CSS, and JavaScript.

## Project Structure

- `CrossFitParkHill/` — Django project settings, URLs, WSGI/ASGI configuration
- `core/` — Home, About, and Contact pages (`ContactMessage` model & `ContactForm`)
- `accounts/` — Registration, login, logout, and protected member dashboard
- `members/` — Member profile model, form, and protected profile view
- `trainers/` — Trainer model and public coaching roster
- `membership_plans/` — Membership plan model and public plans listing
- `classes/` — Gym class model and public class schedule
- `reservations/` — Reservation model and member-scoped reservation view
- `attendance/` — Attendance record model and member-scoped attendance view
- `administration/` — Staff-only overview dashboard
- `templates/` — Shared `base.html` and app templates
- `static/` — CSS, JavaScript, and image assets
- `media/` — User-uploaded media directory (uploads excluded from Git)

## Local Setup

1. Create and activate a virtual environment (optional if using a global Python environment).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and set your own `DJANGO_SECRET_KEY`.
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Start the development server:
   ```bash
   python manage.py runserver
   ```
6. Run the automated test suite:
   ```bash
   python manage.py test
   ```
