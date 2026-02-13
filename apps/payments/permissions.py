from rest_framework.permissions import BasePermission


class IsWebhook(BasePermission):
    def has_permission(self, request, view):
        return True
