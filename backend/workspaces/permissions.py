from rest_framework.permissions import BasePermission


class IsWorkspaceAdmin(BasePermission):

    def has_object_permission(self, request, view, obj):
        if obj.owner_id == request.user.id:
            return True

        return obj.memberships.filter(
            user=request.user,
            role='ADMIN'
        ).exists()