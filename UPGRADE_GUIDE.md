# 🇮🇳 Grievance Portal — Full Upgrade Guide
## What Changed & How to Apply Everything

---

## 1. File Replacement Checklist

Replace these files in your project with the improved versions from this package:

| File | What Changed |
|------|-------------|
| `project/settings.py` | Fixed timezone, added MEDIA_ROOT, LOGIN_URL, DEFAULT_AUTO_FIELD, SMTP comments |
| `project/urls.py` | Added `static()` for MEDIA serving in dev |
| `grievances/apps.py` | Added `ready()` → now actually connects signals on startup |
| `grievances/decorators.py` | **NEW** — role-based access decorators |
| `grievances/forms.py` | 5MB evidence validation, Bootstrap widget classes |
| `grievances/views.py` | Decorators on all views, search, pagination, CSV export |
| `grievances/urls.py` | Added `/analytics/export-csv/` route |
| `users/forms.py` | Indian phone validation, duplicate email check |
| `templates/base.html` | Full redesign — tricolour, Bootstrap Icons, language switcher |
| `templates/home.html` | Professional hero section |
| `templates/grievances/submit_complaint.html` | Confirmation modal, file size hint |
| `templates/grievances/citizen_dashboard.html` | Search, filter, pagination, empty state |
| `templates/grievances/department_dashboard.html` | Stat cards, search, pagination |
| `templates/grievances/update_complaint.html` | Evidence zoom modal, status guide |
| `templates/grievances/admin_analytics.html` | Summary cards, department workload table |
| `templates/users/login.html` | Polished login card with icons |
| `templates/users/register.html` | Phone input with +91, terms checkbox |
| `templates/users/password_reset.html` | Styled reset form |
| `templates/registration/password_reset_done.html` | **NEW** |
| `templates/registration/password_reset_complete.html` | **NEW** |
| `templates/registration/password_reset_confirm.html` | **NEW** |

---

## 2. First-time Setup Commands

```bash
# After replacing files, run these in order:

# Create the media folder (for uploaded evidence images)
mkdir -p media

# Create the static folder
mkdir -p static/css

# Apply any pending migrations (DEFAULT_AUTO_FIELD won't cause issues)
python manage.py migrate

# Re-seed the database (safe to run again — uses get_or_create)
python manage.py runscript seed   # or: python seed.py

# Start the dev server
python manage.py runserver
```

---

## 3. Translations Setup

### Step 1 — Install gettext (one-time)
```bash
# Windows: Download from https://mlocati.github.io/articles/gettext-iconv-windows.html
# macOS:   brew install gettext && brew link gettext --force
# Linux:   sudo apt-get install gettext
```

### Step 2 — Create locale directories
```bash
mkdir -p locale/hi/LC_MESSAGES
mkdir -p locale/ml/LC_MESSAGES
mkdir -p locale/en/LC_MESSAGES
```

### Step 3 — Extract all translatable strings
```bash
# Run from the project/ directory (where manage.py lives)
python manage.py makemessages -l hi --ignore=venv
python manage.py makemessages -l ml --ignore=venv
python manage.py makemessages -l en --ignore=venv
```
This scans all `{% trans "..." %}` and `_("...")` calls and writes `.po` files.

### Step 4 — Edit the .po files
Open `locale/hi/LC_MESSAGES/django.po` in any text editor.
Fill in the `msgstr` values (pre-filled starter translations are already included in this package).

Example:
```
msgid "File a Complaint"
msgstr "शिकायत दर्ज करें"        # ← fill this in
```

### Step 5 — Compile to binary .mo files
```bash
python manage.py compilemessages
```
Django reads `.mo` files (binary), NOT `.po` files directly.
**Run this every time you edit a .po file.**

### Step 6 — Test language switching
1. Start the server: `python manage.py runserver`
2. Use the language dropdown in the navbar
3. The URL `/i18n/setlang/` handles the switch (already wired in `project/urls.py`)

---

## 4. Real Email (Gmail SMTP) Setup

### Step 1 — Generate a Gmail App Password
1. Go to your Google Account → Security
2. Enable **2-Step Verification** (required)
3. Search for **"App Passwords"**
4. Select app: **Mail**, device: **Other** → name it "Grievance Portal"
5. Copy the 16-character password shown

### Step 2 — Update settings.py
Replace the email section with:
```python
EMAIL_BACKEND     = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST        = 'smtp.gmail.com'
EMAIL_PORT        = 587
EMAIL_USE_TLS     = True
EMAIL_HOST_USER   = 'your-gmail@gmail.com'
EMAIL_HOST_PASSWORD = 'xxxx xxxx xxxx xxxx'   # The 16-char App Password
DEFAULT_FROM_EMAIL = 'India Grievance Portal <your-gmail@gmail.com>'
```

### Step 3 — Test it
```bash
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'It works!', None, ['recipient@example.com'])
```
If you get `1` back, it worked. Check the recipient inbox.

> **Security tip for production:** Never hardcode credentials in settings.py.
> Use environment variables instead:
> ```python
> import os
> EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD')
> ```

---

## 5. CSV Export

The Admin Analytics dashboard now has an **"Export to CSV"** button.
It calls `/grievances/analytics/export-csv/` which is protected by `@admin_required`.

The export includes: ID, Title, Status, Category, Department, Location, Citizen details, Timestamps, Official Remarks.

---

## 6. Security Notes for Production

Before going live, make these changes to `settings.py`:

```python
DEBUG = False
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')   # use env variable
ALLOWED_HOSTS = ['yourdomain.gov.in', 'www.yourdomain.gov.in']

# Add these security headers:
SECURE_HSTS_SECONDS = 31536000
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

Switch to PostgreSQL for production:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

---

## 7. Test Accounts (from seed.py)

| Role | Username | Password |
|------|----------|----------|
| Citizen | Test123 | Test123@password |
| Admin | masteradmin | password |
| Official (Water) | Water_Official | Password@123 |
| Official (Electricity) | Electricity_Official | Password@123 |
| Official (PWD) | Public_Official | Password@123 |
| Official (Municipal) | Municipal_Official | Password@123 |
| Official (Central) | Central_Official | Password@123 |

