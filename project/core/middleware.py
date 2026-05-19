import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection
from django_tenants.utils import get_tenant_model
from urllib.parse import parse_qs
from channels.db import database_sync_to_async

User = get_user_model()
Tenant = get_tenant_model()


class JWTWebSocketMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        query_string = scope.get("query_string", b"").decode()
        params = parse_qs(query_string)
        token = params.get("token", [None])[0]

        if token:
            try:
                payload = jwt.decode(
                    token,
                    settings.SECRET_KEY,
                    algorithms=["HS256"],
                )
                user_id = payload.get("user_id")
                scope["user"] = await self._get_user(user_id)
            except jwt.ExpiredSignatureError:
                scope["user"] = None
            except jwt.InvalidTokenError:
                scope["user"] = None
        else:
            scope["user"] = None

        return await self.app(scope, receive, send)

    @database_sync_to_async
    def _get_user(self, user_id):
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None


class TenantWebSocketMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        host = scope.get("host", [b""])[0].decode().split(":")[0]
        tenant = await self._get_tenant(host)
        scope["tenant"] = tenant
        if tenant:
            connection.set_tenant(tenant)
        return await self.app(scope, receive, send)

    @database_sync_to_async
    def _get_tenant(self, host):
        try:
            domain = host.split(".")[0]
            TenantModel = get_tenant_model()
            return TenantModel.objects.get(domains__domain=host)
        except Exception:
            return None
