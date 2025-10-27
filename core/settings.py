
from pathlib import Path
from celery.schedules import crontab
from dotenv import load_dotenv
import os
import dj_database_url

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv()

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = ['*']


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    'apps.sistema',
    'apps.inteligencia_artificial',
    'django_celery_results',
    'django_celery_beat',
    'oauth2_provider',
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    'whitenoise.middleware.WhiteNoiseMiddleware',
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "core.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "core.wsgi.application"



# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.sqlite3",
#         "NAME": BASE_DIR / "db.sqlite3",
#     }
# }

DATABASES = {
    'default': dj_database_url.config(
        # Lê a variável de ambiente DATABASE_URL fornecida pelo Render
        default=os.getenv('DATABASE_URL'),
        conn_max_age=600,
        ssl_require=True # Render exige conexão SSL
    )
}


CELERY_BEAT_SCHEDULE = {
    # 'processo_max': {
    #     'task': 'apps.sistema.tasks.rodar_processo_max',
    #     'schedule': crontab(hour=14, minute=8),
    # },

    'processo_growth': {
        'task': 'apps.sistema.tasks.rodar_processo_growth',
        'schedule': crontab(hour=15, minute=15),
    },

    # 'processo_darklab': {
    #     'task': 'apps.sistema.tasks.rodar_processo_darklab',
    #     'schedule': crontab(hour=14, minute=16),
    # },

    # 'processo_integralmedica': {
    #     'task': 'apps.sistema.tasks.rodar_processo_integralmedica',
    #     'schedule': crontab(hour=14, minute=20),
    # },

    # 'processo_dux': {
    #     'task': 'apps.sistema.tasks.rodar_processo_dux',
    #     'schedule': crontab(hour=14, minute=24),
    # },

    # 'processo_blackskull': {
    # 'task': 'apps.sistema.tasks.rodar_processo_blackskull',
    # 'schedule': crontab(hour=14, minute=28),
    # },

    # 'processo_nutrify': {
    # 'task': 'apps.sistema.tasks.rodar_processo_nutrify',
    # 'schedule': crontab(hour=14, minute=32),
    # },

    # 'processo_soldiers': {
    # 'task': 'apps.sistema.tasks.rodar_processo_soldiers',
    # 'schedule': crontab(hour=14, minute=36),
    # },

}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]




# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'America/Sao_Paulo'

REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

CELERY_BROKER_URL = REDIS_URL

CELERY_TIMEZONE = 'America/Sao_Paulo'

CELERY_RESULT_BACKEND = 'django-db'

USE_I18N = True

USE_TZ = True

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": REDIS_URL,
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "static/"

# STATICFILES_DIRS = [
#     BASE_DIR / 'static',
# ]

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

GEMINI_KEY = os.getenv("GEMINI_KEY")

AUTH2_DOMAIN = os.environ.get("AUTH2_CLIENT_SECRET")
AUTH2_CLIENT_ID = os.environ.get("AUTH2_CLIENT_SECRET")
AUTH2_CLIENT_SECRET = os.environ.get("AUTH2_CLIENT_SECRET")

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get("EMAIL")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_PASSWORD")

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles') 


# **/migrations/
# !**/migrations/__init__.py