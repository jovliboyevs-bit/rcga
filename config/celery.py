import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('rcga')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()


# Kelajakda AI task shu yerga qo'shiladi:
# @app.task
# def classify_document(publication_id):
#     from apps.publications.models import Publication
#     pub = Publication.objects.get(id=publication_id)
#     # AI model bu yerda ishlaydi
#     pass
