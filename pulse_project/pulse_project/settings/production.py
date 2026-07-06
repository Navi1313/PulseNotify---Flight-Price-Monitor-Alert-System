from .base import *

DEBUG = False
ALLOWED_HOSTS = ['production-domain.com']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'pulse_db'),
        'USER': os.environ.get('DB_USER', 'pulse_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'pulse_password'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
