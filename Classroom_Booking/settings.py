"""
Django settings for Classroom_Booking project.
"""

from corsheaders.defaults import default_headers
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv
import dj_database_url
import os

# ==========================
# JWT
# ==========================
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1000),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}

# ==========================
# CORS
# ==========================
CORS_ALLOW_HEADERS = list(default_headers) + [
    'authorization',
]
CORS_EXPOSE_HEADERS = ['Authorization']
CORS_ALLOW_ALL_ORIGINS = True

# ==========================
# BASE
# ==========================
BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-qjv=gcvjmll4z+viz%)$uayog)zngosizehtrl7x-^6*qr6vjs"
)

DEBUG = False

ALLOWED_HOSTS = ["*"]  # اسم الدومين رح ينضاف تلقائياً

# ==========================
# INSTALLED APPS
# ==========================
INSTALLED_APPS = [
    'corsheaders',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'core',
    'rest_framework',
    'rest_framework.authtoken',
    'rest_framework_simplejwt',
    'channels',
]

# ==========================
# MIDDLEWARE
# ==========================
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# ==========================
# URLS & WSGI/ASGI
# ==========================
ROOT_URLCONF = 'Classroom_Booking.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'Classroom_Booking.wsgi.application'
ASGI_APPLICATION = 'Classroom_Booking.asgi.application'

# ==========================
# DATABASE
# ==========================
load_dotenv()
DATABASES = {
    'default': dj_database_url.config(
        default=os.environ.get("DATABASE_URL")
    )
}

# ==========================
# PASSWORDS
# ==========================
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# ==========================
# LANGUAGE / TIME
# ==========================
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# ==========================
# STATIC & MEDIA
# ==========================
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# ==========================
# DEFAULTS
# ==========================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ==========================
# REST FRAMEWORK
# ==========================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'core.authentication.CustomJWTAuthentication',
    ),
}

# ==========================
# CHANNELS / REDIS
# ==========================
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
        # مبدئياً نخليها InMemory حتى ما نحتاج Redis مجاني
    },
}

# ==========================
# CUSTOM USER
# ==========================
AUTH_USER_MODEL = 'core.User'
