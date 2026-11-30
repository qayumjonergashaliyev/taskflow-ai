from rest_framework.permissions import BasePermission

from workspaces.models import WorkspaceMembership


class IsTaskWorkspaceMember(BasePermission):

    def has_object_permission(self, request, view, obj):
        workspace = obj.project.workspace

        if workspace.owner_id == request.user.id:
            return True

        return WorkspaceMembership.objects.filter(
            workspace=workspace,
            user=request.user
        ).exists()


class CanDeleteTask(BasePermission):

    def has_object_permission(self, request, view, obj):
        workspace = obj.project.workspace

        if workspace.owner_id == request.user.id:
            return True

        membership = WorkspaceMembership.objects.filter(
            workspace=workspace,
            user=request.user
        ).first()

        if not membership:
            return False

        return (
            membership.role == WorkspaceMembership.Role.ADMIN or
            obj.created_by_id == request.user.id
        )