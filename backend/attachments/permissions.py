from rest_framework.permissions import BasePermission


class IsAttachmentWorkspaceMember(BasePermission):
    def has_object_permission(self, request, view, obj):
        workspace = obj.task.project.workspace

        return (
            workspace.owner_id == request.user.id
            or workspace.memberships.filter(
                user=request.user
            ).exists()
        )