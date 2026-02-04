# GetYourGuide Clone - Setup Instructions

## Complete Step-by-Step Setup Guide

### 1. System Requirements

- Python 3.12 or higher
- PostgreSQL 14+ (recommended for production)
- pip (Python package manager)
- Virtual environment tool (venv)

### 2. Project Setup

#### Step 1: Extract/Navigate to Project

```bash
cd getyourguide_clone
```

#### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3.12 -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

#### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 4: Environment Configuration

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your settings
nano .env  # or use any text editor
```

**Minimum required .env configuration:**

```env
DEBUG=True
SECRET_KEY=your-secret-key-change-this-in-production
ALLOWED_HOSTS=localhost,127.0.0.1

# For SQLite (development)
# No database config needed - SQLite is default

# For PostgreSQL (production)
DB_NAME=getyourguide_db
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```

#### Step 5: Database Setup

**Option A: SQLite (Development - Default)**

No additional setup required. SQLite will be created automatically.

**Option B: PostgreSQL (Production)**

```bash
# Install PostgreSQL (Ubuntu/Debian)
sudo apt-get install postgresql postgresql-contrib

# Start PostgreSQL
sudo service postgresql start

# Create database
sudo -u postgres createdb getyourguide_db

# Create user (optional)
sudo -u postgres createuser -P your_username
```

Update `project/settings.py` to use PostgreSQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env('DB_NAME', default='getyourguide_db'),
        'USER': env('DB_USER', default='postgres'),
        'PASSWORD': env('DB_PASSWORD', default='password'),
        'HOST': env('DB_HOST', default='localhost'),
        'PORT': env('DB_PORT', default='5432'),
    }
}
```

#### Step 6: Run Migrations

```bash
python manage.py migrate
```

#### Step 7: Create Superuser

```bash
python manage.py createsuperuser
```

Enter:
- Email address
- Username
- Password (twice)

#### Step 8: Create Required Directories

```bash
mkdir -p media/avatars media/tours/main media/tours/gallery media/categories
mkdir -p logs
mkdir -p staticfiles
```

#### Step 9: Collect Static Files

```bash
python manage.py collectstatic --noinput
```

#### Step 10: Run Development Server

```bash
python manage.py runserver
```

Visit:
- Website: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

### 3. Initial Data Setup

#### Create Categories

1. Log in to admin panel: http://127.0.0.1:8000/admin/
2. Go to "Tours" → "Categories"
3. Click "Add Category"
4. Create categories like:
   - Adventure (icon: fa-hiking)
   - Cultural (icon: fa-landmark)
   - Food & Drink (icon: fa-utensils)
   - Nature (icon: fa-tree)
   - City Tours (icon: fa-city)

#### Create Sample Tours

1. Go to "Tours" → "Tours"
2. Click "Add Tour"
3. Fill in:
   - Title: "Sunset Sailing in Barcelona"
   - Description: Full tour description
   - Location: "Barcelona, Spain"
   - Price: 75.00
   - Duration: 3 hours
   - Max participants: 20
   - Upload an image
   - Select categories
   - Mark as "Active" and "Featured"

### 4. Production Deployment

#### Environment Variables

```env
DEBUG=False
SECRET_KEY=your-strong-secret-key-min-50-chars
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# PostgreSQL
DB_NAME=getyourguide_db
DB_USER=your_db_user
DB_PASSWORD=your-strong-password
DB_HOST=localhost
DB_PORT=5432

# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

#### Security Settings

In `project/settings.py`, ensure these are set for production:

```python
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com']

# Security middleware
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

#### Using Gunicorn

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn project.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

#### Using Nginx (Recommended)

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location /static/ {
        alias /path/to/getyourguide_clone/staticfiles/;
    }
    
    location /media/ {
        alias /path/to/getyourguide_clone/media/;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 5. Common Commands

```bash
# Run development server
python manage.py runserver

# Run with specific port
python manage.py runserver 8080

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Run shell
python manage.py shell

# Check for errors
python manage.py check

# Create app
python manage.py startapp appname
```

### 6. Troubleshooting

#### Issue: "ModuleNotFoundError"

```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate      # Windows

# Reinstall requirements
pip install -r requirements.txt
```

#### Issue: "Permission denied" for media files

```bash
# Set correct permissions
chmod -R 755 media/
chown -R www-data:www-data media/  # For production
```

#### Issue: "Static files not loading"

```bash
# Collect static files
python manage.py collectstatic --clear --noinput

# Check STATIC_ROOT in settings
```

#### Issue: "Database connection failed"

```bash
# Check PostgreSQL is running
sudo service postgresql status

# Verify credentials in .env file
# Test connection
psql -U postgres -d getyourguide_db -h localhost
```

### 7. Project Structure Overview

```
getyourguide_clone/
├── apps/
│   ├── accounts/          # User authentication
│   ├── tours/             # Tours & categories
│   └── bookings/          # Booking system
├── project/               # Django settings
├── templates/             # HTML templates
├── static/                # CSS, JS, images
├── media/                 # User uploads
├── manage.py              # Django commands
├── requirements.txt       # Dependencies
└── .env                   # Environment variables
```

### 8. Features Checklist

- [x] User registration & login
- [x] User profile management
- [x] Tour listing with search & filter
- [x] Tour detail pages
- [x] Category browsing
- [x] Booking system
- [x] Booking management
- [x] Review system
- [x] Admin panel
- [x] Responsive design
- [x] SEO-friendly URLs
- [x] Email notifications

### 9. Next Steps

1. **Customize Design**: Modify `static/css/style.css`
2. **Add Payment**: Integrate Stripe/PayPal
3. **Add Maps**: Integrate Google Maps
4. **Multi-language**: Add Django i18n
5. **API**: Add Django REST Framework

---

For support, contact: support@getyourguide.com
