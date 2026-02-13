from rest_framework.permissions import BasePermission

from apps.accounts.models import UserType


class IsClient(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.user_type == UserType.CLIENT


class IsMaster(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.user_type == UserType.MASTER


class CanViewOrder(BasePermission):
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        if request.user.user_type == UserType.CLIENT:
            return obj.client_id == request.user.id
        if request.user.user_type == UserType.MASTER:
            return obj.master_id == request.user.id or obj.master_id is None
        return False


class IsOrderParticipant(BasePermission):
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        return obj.client_id == request.user.id or obj.master_id == request.user.id
