# core/approval_store.py
import uuid
import json
from datetime import timedelta
from typing import Optional, List, Dict
import redis
from django.conf import settings

# نستخدم نفس إعدادات ريدِس تبع القنوات (channels_redis)
REDIS_HOST, REDIS_PORT = settings.CHANNEL_LAYERS['default']['CONFIG']['hosts'][0]
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=1, decode_responses=True)  # db=1 فقط حتى ما نخلط قنوات الشات

KEY_PREFIX = "approval:"
QUEUE_KEY = "approval:queue"
REQUEST_TTL = 60 * 60       # 1 ساعة
DONE_TTL = 60 * 5           # 5 دقائق بعد الحسم

def _key(req_id: str) -> str:
    return f"{KEY_PREFIX}{req_id}"

def create_request(text: str) -> str:
    req_id = str(uuid.uuid4())
    data = {"id": req_id, "text": text, "status": "pending"}
    pipe = r.pipeline()
    for field, value in data.items():
      pipe.hset(_key(req_id), field, value)
    pipe.expire(_key(req_id), REQUEST_TTL)
    pipe.rpush(QUEUE_KEY, req_id)  # لعرضه بصفحة الأدمن
    pipe.execute()
    return req_id

def list_pending() -> List[Dict[str, str]]:
    ids = r.lrange(QUEUE_KEY, 0, -1)
    out = []
    for req_id in ids:
        d = r.hgetall(_key(req_id))
        if d and d.get("status") == "pending":
            out.append({"id": d["id"], "text": d["text"]})   # رجّع كل الحقول بدل بس id/text
        else:
            r.lrem(QUEUE_KEY, 0, req_id)
    return out

def decide(req_id: str, approved: bool) -> bool:
    if not r.exists(_key(req_id)):
        return False
    pipe = r.pipeline()
    pipe = r.pipeline()
    updates = {
        "status": "done",
        "result": "true" if approved else "false"
    }
    for field, value in updates.items():
        pipe.hset(_key(req_id), field, value)
    pipe.lrem(QUEUE_KEY, 0, req_id)
    pipe.expire(_key(req_id), DONE_TTL)
    pipe.execute()
    return True

def get_status(req_id: str) -> Optional[Dict[str, str]]:
    d = r.hgetall(_key(req_id))
    return d or None
