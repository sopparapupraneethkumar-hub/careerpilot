import os
from pathlib import Path
from dotenv import load_dotenv

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from project root .env or backend .env
root_env = BASE_DIR.parent / '.env'
if root_env.exists():
    load_dotenv(root_env)
else:
    load_dotenv(BASE_DIR / '.env')

# Quick-start development settings - unsuitable for production
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'careerpilot-insecure-dev-secret-key-32chars')

DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 't')

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1,0.0.0.0').split(',')

# Application definition
INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'core',
    'users',
    'profiles',
    'resumes',
    'jobs',
    'recommendations',
    'skills',
    'applications',
    'interviews',
    'agents',
    'rag',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'core.security.JWTAuthenticationMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# In MongoDB mode, we don't rely on relational DB tables, but provide dummy sqlite for standard django internals
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# MongoDB Atlas Settings
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/careerpilot')
MONGODB_DATABASE = os.getenv('MONGODB_DATABASE', 'careerpilot')

# JWT Authentication Configuration
JWT_SECRET = os.getenv('JWT_SECRET', 'careerpilot-jwt-secure-signing-secret-key-32chars')
JWT_ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
JWT_EXPIRATION_HOURS = int(os.getenv('JWT_EXPIRATION_HOURS', '72'))

# AI / LLM / Embedding Configuration
LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'local')
LLM_MODEL = os.getenv('LLM_MODEL', 'gemini-1.5-flash')
LLM_API_KEY = os.getenv('LLM_API_KEY', '')

EMBEDDING_PROVIDER = os.getenv('EMBEDDING_PROVIDER', 'local')
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'text-embedding-004')
EMBEDDING_API_KEY = os.getenv('EMBEDDING_API_KEY', '')

# File Upload Settings
MAX_UPLOAD_SIZE_MB = int(os.getenv('MAX_UPLOAD_SIZE_MB', '10'))
MEDIA_ROOT = BASE_DIR / 'media'
MEDIA_URL = '/media/'

# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'core.security.JWTRestAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'EXCEPTION_HANDLER': 'core.exceptions.custom_exception_handler',
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}

# CORS Configuration
CORS_ALLOW_ALL_ORIGINS = DEBUG
CORS_ALLOWED_ORIGINS = [
    origin.strip() for origin in os.getenv(
        'CORS_ALLOWED_ORIGINS',
        'http://localhost:3000,http://127.0.0.1:3000'
    ).split(',') if origin.strip()
]
CORS_ALLOW_CREDENTIALS = True

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
