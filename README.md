# GetYourGuide Clone

A professional Django-based travel booking platform similar to GetYourGuide.com. This application allows users to discover, search, and book tours and experiences worldwide.

## Features

### User Features
- **User Authentication**: Registration, login, logout, password reset
- **User Profile**: Manage personal information, avatar, and preferences
- **Tour Discovery**: Browse tours by category, search by location/keywords
- **Tour Details**: View comprehensive tour information with images, ratings, reviews
- **Booking System**: Book tours with date selection, participant count
- **Booking Management**: View booking history, modify or cancel bookings
- **Reviews**: Write reviews for completed tours
- **Responsive Design**: Mobile-friendly interface with Bootstrap 5

### Admin Features
- **Django Admin**: Full CRUD operations for all models
- **Tour Management**: Create and manage tours with images, pricing, availability
- **Category Management**: Organize tours by categories
- **Booking Management**: View and manage all bookings
- **Review Moderation**: Approve or reject user reviews
- **User Management**: Manage user accounts and permissions

## Technology Stack

- **Backend**: Django 5.0+ (Python 3.12+)
- **Database**: PostgreSQL (production), SQLite (development)
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Authentication**: Django's built-in authentication system
- **Static Files**: WhiteNoise for production
- **Media Files**: Django's file upload system

## Project Structure

```
getyourguide_clone/
├── project/                    # Django project configuration
│   ├── __init__.py
│   ├── settings.py            # Main settings
│   ├── urls.py                # URL routing
│   ├── wsgi.py                # WSGI configuration
│   └── asgi.py                # ASGI configuration
├── apps/
│   ├── accounts/              # User authentication & profiles
│   │   ├── models.py          # Custom User model
│   │   ├── views.py           # Authentication views
│   │   ├── forms.py           # User forms
│   │   ├── urls.py            # URL patterns
│   │   ├── admin.py           # Admin configuration
│   │   └── signals.py         # Signal handlers
│   ├── tours/                 # Tours & experiences
│   │   ├── models.py          # Tour, Category, Review models
│   │   ├── views.py           # Tour listing & detail views
│   │   ├── forms.py           # Search & review forms
│   │   ├── urls.py            # URL patterns
│   │   ├── admin.py           # Admin configuration
│   │   └── context_processors.py  # Global context data
│   └── bookings/              # Booking system
│       ├── models.py          # Booking, Payment models
│       ├── views.py           # Booking views
│       ├── forms.py           # Booking forms
│       ├── urls.py            # URL patterns
│       ├── admin.py           # Admin configuration
│       └── signals.py         # Signal handlers
├── templates/                 # HTML templates
│   ├── base.html              # Base template
│   ├── includes/              # Reusable components
│   ├── accounts/              # Account templates
│   ├── tours/                 # Tour templates
│   └── bookings/              # Booking templates
├── static/                    # Static files (CSS, JS, images)
│   ├── css/
│   ├── js/
│   └── images/
├── media/                     # User-uploaded files
├── requirements.txt           # Python dependencies
├── manage.py                  # Django management script
└── README.md                  # This file
```

## Installation

### Prerequisites
- Python 3.12 or higher
- PostgreSQL (for production)
- pip (Python package manager)

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd getyourguide_clone
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` file with your configuration:

```env
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (PostgreSQL for production)
DB_NAME=getyourguide_db
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432

# Email settings
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

### Step 5: Setup Database

For development (SQLite - default):
```bash
python manage.py migrate
```

For production (PostgreSQL):
1. Create PostgreSQL database:
```bash
createdb getyourguide_db
```

2. Update `.env` with PostgreSQL credentials

3. Run migrations:
```bash
python manage.py migrate
```

### Step 6: Create Superuser

```bash
python manage.py createsuperuser
```

### Step 7: Collect Static Files

```bash
python manage.py collectstatic
```

### Step 8: Run Development Server

```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

Admin panel: http://127.0.0.1:8000/admin/

## Usage

### Creating Tours (Admin)

1. Log in to the admin panel
2. Go to "Tours" → "Tours"
3. Click "Add Tour"
4. Fill in tour details:
   - Title, description, location
   - Price and duration
   - Upload images
   - Select categories
   - Add highlights, inclusions, exclusions

### Managing Categories (Admin)

1. Go to "Tours" → "Categories"
2. Create categories like "Adventure", "Cultural", "Food & Drink"
3. Assign icons and images for visual representation

### Booking a Tour (User)

1. Browse tours on the home page or search
2. Click on a tour to view details
3. Click "Book Now"
4. Select date and number of persons
5. Fill contact information
6. Confirm booking

### Writing Reviews (User)

1. Complete a booked tour
2. Go to the tour detail page
3. Click "Write a Review"
4. Rate and share your experience

## Models

### User (Custom)
- Email (primary identifier)
- First name, last name
- Phone number
- Avatar
- Bio, birth date, location
- Newsletter subscription

### Tour
- Title, slug, subtitle, description
- Categories (Many-to-Many)
- Location, meeting point, coordinates
- Price, original price, currency
- Duration (value and unit)
- Max/min participants
- Difficulty level, age restriction
- Languages
- Images
- Rating, review count
- Status flags (active, featured, verified)
- SEO fields

### Category
- Name, slug, description
- Icon, image
- Order, status

### Review
- Tour (ForeignKey)
- User (ForeignKey)
- Rating (1-5)
- Title, comment
- Approval status
- Helpful count

### Booking
- Booking number (unique)
- User, Tour (ForeignKeys)
- Booking date, number of persons
- Contact information
- Pricing details
- Status (pending, confirmed, cancelled, completed)
- Payment status
- Cancellation info

## API Endpoints

### Accounts
- `GET/POST /accounts/register/` - User registration
- `GET/POST /accounts/login/` - User login
- `POST /accounts/logout/` - User logout
- `GET /accounts/profile/` - User profile
- `GET/POST /accounts/profile/edit/` - Edit profile
- `GET/POST /accounts/password/change/` - Change password
- `GET/POST /accounts/password/reset/` - Password reset

### Tours
- `GET /` - Home page
- `GET /tours/` - Tour list with search/filter
- `GET /tour/<slug>/` - Tour detail
- `GET /category/<slug>/` - Category detail
- `GET /search/?q=<query>` - Search results
- `GET/POST /tour/<slug>/review/` - Write review

### Bookings
- `GET /bookings/` - User's bookings
- `GET /bookings/<booking_number>/` - Booking detail
- `GET/POST /bookings/create/<slug>/` - Create booking
- `GET/POST /bookings/<booking_number>/update/` - Update booking
- `GET/POST /bookings/<booking_number>/cancel/` - Cancel booking
- `GET /bookings/confirmation/success/` - Booking confirmation

## Security Features

- CSRF protection on all forms
- Password validation
- Login required decorators for protected views
- Secure password hashing
- XSS protection
- Clickjacking protection (X-Frame-Options)

## Production Deployment

### Environment Variables
Set `DEBUG=False` and configure:
- `SECRET_KEY` (strong, random key)
- `ALLOWED_HOSTS` (your domain)
- Database credentials
- Email backend settings

### Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### Database Migration
```bash
python manage.py migrate
```

### Using Gunicorn
```bash
gunicorn project.wsgi:application --bind 0.0.0.0:8000
```

### Using WhiteNoise
Static files are served via WhiteNoise (configured in settings).

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

This project is for educational purposes. All rights reserved.

## Support

For support, email support@getyourguide.com or open an issue.

---

Built with Django and Bootstrap 5.
