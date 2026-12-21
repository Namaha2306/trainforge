import pymysql
pymysql.install_as_MySQLdb()
# ============================================================
# TrainForge — Django Settings
# ============================================================
# All sensitive values are loaded from the .env file
# using python-dotenv so they are never hardcoded here.
# ============================================================

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent


# ── Security ──────────────────────────────────────────────────
# Secret key — loaded from .env, never hardcoded
SECRET_KEY = os.getenv('SECRET_KEY', 'fallback-insecure-key-change-me')

# Debug mode — True locally, False on UQCloud
DEBUG = os.getenv('DEBUG', 'True') == 'True'

# Allowed hosts — comma separated in .env
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost').split(',')


# ── Installed Apps ────────────────────────────────────────────
INSTALLED_APPS = [
    # Django built-in apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',        # required by allauth

    # Third-party apps
    'allauth',                     # social authentication
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',

    # Our TrainForge app
    'core',
]

# Required by django-allauth
SITE_ID = 1


# ── Middleware ────────────────────────────────────────────────
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # serves static files
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',       # CSRF protection
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',    # allauth middleware
]


# ── URL Configuration ─────────────────────────────────────────
ROOT_URLCONF = 'config.urls'


# ── Templates ─────────────────────────────────────────────────
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        # Look for templates in the top-level templates/ folder
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',  # required by allauth
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


# ── WSGI ──────────────────────────────────────────────────────
WSGI_APPLICATION = 'config.wsgi.application'


# ── Database ──────────────────────────────────────────────────
# SQLite locally, PostgreSQL on UQCloud
# Switch by changing DB_ENGINE in .env
DB_ENGINE = os.getenv('DB_ENGINE', 'django.db.backends.sqlite3')

if DB_ENGINE == 'django.db.backends.sqlite3':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / os.getenv('DB_NAME', 'db.sqlite3'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': DB_ENGINE,
            'NAME':     os.getenv('DB_NAME'),
            'USER':     os.getenv('DB_USER'),
            'PASSWORD': os.getenv('DB_PASSWORD'),
            'HOST':     os.getenv('DB_HOST', 'localhost'),
            'PORT':     os.getenv('DB_PORT', '5432'),
        }
    }


# ── Custom User Model ─────────────────────────────────────────
# We extend AbstractUser to add role and subscription fields
AUTH_USER_MODEL = 'core.User'


# ── Authentication ────────────────────────────────────────────
AUTHENTICATION_BACKENDS = [
    # Standard Django auth (username/password)
    'django.contrib.auth.backends.ModelBackend',
    # Allauth auth (Google OAuth etc)
    'allauth.account.auth_backends.AuthenticationBackend',
]

# Where to redirect after login/logout
LOGIN_URL          = '/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# Allauth settings
ACCOUNT_LOGIN_METHODS = {'username', 'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*', 'username*', 'password1*', 'password2*']
ACCOUNT_EMAIL_VERIFICATION = 'none'   # skip email verification for now

# Google OAuth credentials
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'APP': {
            'client_id':     os.getenv('GOOGLE_CLIENT_ID', ''),
            'secret':        os.getenv('GOOGLE_CLIENT_SECRET', ''),
            'key':           '',
        },
        'SCOPE': ['profile', 'email'],
    }
}


# ── Password Validation ───────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ── Internationalisation ──────────────────────────────────────
LANGUAGE_CODE = 'en-au'
TIME_ZONE     = 'Australia/Brisbane'
USE_I18N      = True
USE_TZ        = True


# ── Static Files ──────────────────────────────────────────────
STATIC_URL  = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']   # local static folder
STATIC_ROOT = BASE_DIR / 'staticfiles'     # collected for production

# ── Media Files (uploaded images etc) ────────────────────────
MEDIA_URL  = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# ── Default Primary Key ───────────────────────────────────────
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# ── LLM API (advanced feature) ───────────────────────────────
LLM_API_KEY = os.getenv('LLM_API_KEY', '')
LLM_API_URL = os.getenv('LLM_API_URL', '')


# ── Security Settings for Production ─────────────────────────
if not DEBUG:
    SECURE_SSL_REDIRECT         = True    # force HTTPS
    SECURE_HSTS_SECONDS         = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SESSION_COOKIE_SECURE       = True
    CSRF_COOKIE_SECURE          = True
