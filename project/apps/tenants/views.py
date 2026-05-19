from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import TenantRegisterSerializer, TenantSerializer
from .services import register_tenant
from core.permissions import IsTenantAdmin


class TenantViewSet(GenericViewSet):
    queryset = None

    def get_serializer_class(self):
        if self.action == "register":
            return TenantRegisterSerializer
        return TenantSerializer

    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def register(self, request):
        serializer = TenantRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tenant = register_tenant(
            name=serializer.validated_data["name"],
            domain_name=serializer.validated_data["domain"],
            plan=serializer.validated_data["plan"],
            admin_email=serializer.validated_data["admin_email"],
            admin_password=serializer.validated_data["admin_password"],
        )
        return Response(
            TenantSerializer(tenant).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["get"])
    def me(self, request):
        tenant = request.tenant
        serializer = TenantSerializer(tenant)
        return Response(serializer.data)

    @me.mapping.patch
    def update_me(self, request):
        self.check_object_permissions(request, request.tenant)
        serializer = TenantSerializer(request.tenant, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
