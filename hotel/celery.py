from __future__ import absolute_import, unicode_literals
import os
from celery import Celery

# Django settings faylini ko'rsatamiz
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel.settings')

app = Celery('hotel')

# Django settings'dan Celery sozlamalarini olish
app.config_from_object('django.conf:settings', namespace='CELERY')

# Har bir app ichidagi tasks.py faylni avtomatik yuklash
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
