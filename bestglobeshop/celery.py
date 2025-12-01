# from celery import Celery
# import os
# from dotenv import load_dotenv
# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bestglobeshop.settings')

# app = Celery('bestglobeshop')
# app.config_from_object('django.conf:settings', namespace='CELERY')
# app.autodiscover_tasks()

# backend/bestglobeshop/celery.py

from celery import Celery
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bestglobeshop.settings')

# Initialize Celery
app = Celery(
    'bestglobeshop',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://127.0.0.1:6379/1'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://127.0.0.1:6379/1')
)

# Load configuration from Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Use solo pool on Windows to avoid PermissionError
app.conf.worker_pool = 'solo'

# Auto-discover tasks from installed apps
app.autodiscover_tasks()
