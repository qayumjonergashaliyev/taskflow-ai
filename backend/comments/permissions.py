from rest_framework.permissions import BasePermission


class IsCommentWorkspaceMember(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.task.project.workspace.memberships.filter(
            user=request.user
        ).exists() or (
            obj.task.project.workspace.owner_id == request.user.id
        )