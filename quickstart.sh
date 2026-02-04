#!/bin/bash
# GetYourGuide Clone - Quick Start Script

echo "==================================="
echo "GetYourGuide Clone - Quick Start"
echo "==================================="
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo ""
echo "[1/7] Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "[2/7] Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "[3/7] Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "[4/7] Installing dependencies..."
pip install -r requirements.txt

# Create .env file if not exists
echo "[5/7] Setting up environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please edit it with your settings."
fi

# Create directories
echo "[6/7] Creating directories..."
mkdir -p media/avatars media/tours/main media/tours/gallery media/categories
mkdir -p logs
mkdir -p staticfiles

# Run migrations
echo "[7/7] Running migrations..."
python manage.py migrate

echo ""
echo "==================================="
echo "Setup Complete!"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your settings"
echo "2. Create superuser: python manage.py createsuperuser"
echo "3. Run server: python manage.py runserver"
echo "4. Visit: http://127.0.0.1:8000/"
echo ""
echo "Admin panel: http://127.0.0.1:8000/admin/"
echo ""
