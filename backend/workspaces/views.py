from django.contrib.auth import get_user_model

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from rest_framework.views import APIView

from .models import Workspace, WorkspaceMembership
from .serializers import (
    WorkspaceSerializer,
    WorkspaceMembershipSerializer,
)

from notifications.models import Notification
from notifications.services import create_notification


User = get_user_model()


class WorkspaceListCreateView(generics.ListCreateAPIView):
    serializer_class = WorkspaceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Workspace.objects.filter(
            memberships__user=self.request.user
        ).distinct()

    def perform_create(self, serializer):
        workspace = serializer.save(owner=self.request.user)

        WorkspaceMembership.objects.create(
            workspace=workspace,
            user=self.request.user,
            role=WorkspaceMembership.Role.ADMIN
        )


class WorkspaceMembersView(APIView):
    permission_classes = [IsAuthenticated]

    def get_workspace(self, workspace_id, user):
        workspace = Workspace.objects.filter(
            id=workspace_id
        ).first()

        if not workspace:
            return None

        is_member = WorkspaceMembership.objects.filter(
            workspace=workspace,
            user=user
        ).exists()

        if not is_member and workspace.owner_id != user.id:
            raise PermissionDenied(
                "You are not a workspace member."
            )

        return workspace

    def get(self, request, workspace_id):
        workspace = self.get_workspace(
            workspace_id,
            request.user
        )

        if workspace is None:
            return Response(
                {"detail": "Workspace not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        members = WorkspaceMembership.objects.filter(
            workspace=workspace
        )

        serializer = WorkspaceMembershipSerializer(
            members,
            many=True
        )

        return Response(serializer.data)

    def post(self, request, workspace_id):
        workspace = self.get_workspace(
            workspace_id,
            request.user
        )

        if workspace is None:
            return Response(
                {"detail": "Workspace not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        is_admin = (
            workspace.owner_id == request.user.id
            or WorkspaceMembership.objects.filter(
                workspace=workspace,
                user=request.user,
                role=WorkspaceMembership.Role.ADMIN
            ).exists()
        )

        if not is_admin:
            raise PermissionDenied(
                "Only admins can add members."
            )

        user_id = request.data.get('user')
        target_user = User.objects.filter(id=user_id).first()

        if not target_user:
            return Response(
                {"detail": "User not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        membership, created = (
            WorkspaceMembership.objects.get_or_create(
                workspace=workspace,
                user=target_user,
                defaults={
                    'role': WorkspaceMembership.Role.MEMBER
                }
            )
        )

        if not created:
            return Response(
                {"detail": "User is already a member."},
                status=status.HTTP_400_BAD_REQUEST
            )

        create_notification(
            recipient=target_user,
            notification_type=Notification.Type.MEMBER_ADDED,
            title='Added to a workspace',
            message=(
                f'You have been added to the workspace: '
                f'{workspace.name}'
            )
        )

        return Response(
            WorkspaceMembershipSerializer(membership).data,
            status=status.HTTP_201_CREATED
        )


class WorkspaceMemberRoleView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, workspace_id, member_id):
        workspace = Workspace.objects.filter(
            id=workspace_id
        ).first()

        if not workspace:
            return Response(
                {"detail": "Workspace not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        is_admin = (
            workspace.owner_id == request.user.id
            or WorkspaceMembership.objects.filter(
                workspace=workspace,
                user=request.user,
                role=WorkspaceMembership.Role.ADMIN
            ).exists()
        )

        if not is_admin:
            raise PermissionDenied(
                "Only admins can change member roles."
            )

        membership = WorkspaceMembership.objects.filter(
            workspace=workspace,
            id=member_id
        ).first()

        if not membership:
            return Response(
                {"detail": "Member not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        new_role = request.data.get('role')

        if new_role not in WorkspaceMembership.Role.values:
            return Response(
                {"detail": "Invalid role."},
                status=status.HTTP_400_BAD_REQUEST
            )

        membership.role = new_role
        membership.save(update_fields=['role'])

        return Response(
            WorkspaceMembershipSerializer(membership).data
        )
