import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")
django.setup()

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from core.middleware import JWTWebSocketMiddleware, TenantWebSocketMiddleware

django_asgi_app = get_asgi_application()

from django.urls import re_path
from apps.tracking.consumers import DriverLocationConsumer, RideTrackingConsumer, RideEventsConsumer
from apps.notifications.consumers import NotificationConsumer

ws_patterns = [
    re_path(r"ws/driver/(?P<driver_id>\d+)/location/$", DriverLocationConsumer.as_asgi()),
    re_path(r"ws/ride/(?P<ride_id>\d+)/track/$", RideTrackingConsumer.as_asgi()),
    re_path(r"ws/ride/(?P<ride_id>\d+)/events/$", RideEventsConsumer.as_asgi()),
    re_path(r"ws/notifications/$", NotificationConsumer.as_asgi()),
]

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": JWTWebSocketMiddleware(
        TenantWebSocketMiddleware(
            URLRouter(ws_patterns)
        )
    ),
})
