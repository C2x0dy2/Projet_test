"""
Settings de test - désactive les packages optionnels incompatibles
"""
from .settings import *

# ✅ Désactiver django_cron (incompatible avec Django 6.0)
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != 'django_cron']

# ✅ Vider la config de cron
CRON_CLASSES = []

# ✅ Base de données en mémoire pour tests rapides
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# ✅ Configuration de test supplémentaire
DEBUG = True
ALLOWED_HOSTS = ['*']
SECRET_KEY = 'test-secret-key-not-for-production'