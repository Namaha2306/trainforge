#!/bin/bash
# ============================================================
# TrainForge — UQCloud Deployment Script
# ============================================================
# Run this on your UQCloud server after uploading the code.
# Usage: bash deploy.sh
# ============================================================

set -e  # stop on any error

echo "=== TrainForge Deployment ==="

# 1. Install Python dependencies
echo "Installing dependencies..."
pip install -r requirements.txt --quiet

# 2. Collect static files (CSS/JS → staticfiles/ for Nginx)
echo "Collecting static files..."
python manage.py collectstatic --noinput --settings=config.settings_production

# 3. Run database migrations
echo "Running migrations..."
python manage.py migrate --settings=config.settings_production

echo "Done! Now restart Gunicorn:"
echo "  sudo systemctl restart gunicorn"
