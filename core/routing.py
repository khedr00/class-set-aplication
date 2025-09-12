from django.urls import re_path
from . import consumers
from django.urls import re_path
from .consumers import ApprovalConsumer

websocket_urlpatterns = [
    re_path(r'ws/hall/(?P<hall_id>\d+)/$', consumers.HallConsumer.as_asgi()),
    re_path(r"^ws/approval/(?P<request_id>[0-9a-f\-]+)/$", ApprovalConsumer.asgi()),
]
