"""Celery application configuration."""
from celery import Celery
from config import settings

celery_app = Celery(
    'clearcar',
    broker=settings.CELERY_BROKER_URL,
    include=['tasks.report_tasks']
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Asia/Kolkata',
    enable_utc=True,
    task_ignore_result=True,  # reports are saved in the database
    broker_transport_options={'socket_connect_timeout': 2, 'socket_timeout': 10},
    task_time_limit=300,  # 5 minutes max
    task_soft_time_limit=240,  # 4 minutes soft limit
)
