from rest_framework.permissions import BasePermission


class IsRider(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "RIDER"


class IsDriver(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "DRIVER"


class IsTenantAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "TENANT_ADMIN"


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "SUPERADMIN"


class IsRiderOrDriver(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ("RIDER", "DRIVER")
