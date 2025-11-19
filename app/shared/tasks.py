import logging

from celery import Celery
from celery.signals import task_failure, task_success

from app.shared.config import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)

celery_app = Celery(
    "financial_aggregator",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.normalisation.worker", "app.categorisation.worker"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=240,  # 4 minutes
    worker_prefetch_multiplier=4,
    worker_max_tasks_per_child=1000,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_routes={
        "app.normalisation.worker.*": {"queue": "normalisation"},
        "app.categorisation.worker.*": {"queue": "categorisation"},
    },
)


@task_failure.connect
def task_failure_handler(sender=None, task_id=None, exception=None, **kwargs):
    logger.error(f"Task {task_id} failed: {exception}")


@task_success.connect
def task_success_handler(sender=None, result=None, **kwargs):
    logger.info(f"Task completed successfully")
