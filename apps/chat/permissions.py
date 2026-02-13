from rest_framework.permissions import BasePermission


class IsRoomParticipant(BasePermission):
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        order = obj.order
        return order.client_id == request.user.id or order.master_id == request.user.id
