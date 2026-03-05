from redis import Redis
from rq import Queue
from .config import settings

def get_queue() -> Queue:
    redis = Redis.from_url(settings.redis_url)
    return Queue(name=settings.rq_queue, connection=redis)
