# ============================================================
# TrainForge — Production Settings (UQCloud)
# ============================================================
# This file extends base settings with production-specific config.
# On UQCloud, set DJANGO_SETTINGS_MODULE=config.settings_production
# ============================================================

from .settings import *

# Never True in production
DEBUG = False

# Your UQCloud domain — update this before deploying
# e.g. ALLOWED_HOSTS = ['your-domain.example']
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost').split(',')

# Use PostgreSQL on UQCloud
DATABASES = {
    'default': {
        'ENGINE':   'django.db.backends.postgresql',
        'NAME':     os.getenv('DB_NAME', 'trainforge'),
        'USER':     os.getenv('DB_USER', 'trainforge'),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST':     os.getenv('DB_HOST', 'localhost'),
        'PORT':     os.getenv('DB_PORT', '5432'),
    }
}

# Static files collected into staticfiles/ for Nginx to serve
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Security
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_SECURE   = True
CSRF_COOKIE_SECURE      = True
