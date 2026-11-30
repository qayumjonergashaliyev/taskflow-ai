from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Comment
from .serializers import CommentSerializer
from .selectors import get_user_comments
from .services import (
    create_comment,
    update_comment,
    delete_comment,
)
from .permissions import IsCommentWorkspaceMember


class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = get_user_comments(self.request.user)

        task_id = self.request.query_params.get('task')

        if task_id:
            queryset = queryset.filter(task_id=task_id)

        return queryset

    def perform_create(self, serializer):
        self.created_comment = create_comment(
            user=self.request.user,
            task_id=serializer.validated_data['task'].id,
            content=serializer.validated_data['content'],
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        self.perform_create(serializer)

        output = self.get_serializer(self.created_comment)

        from rest_framework.response import Response
        from rest_framework import status

        return Response(
            output.data,
            status=status.HTTP_201_CREATED
        )


class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [
        IsAuthenticated,
        IsCommentWorkspaceMember,
    ]

    def get_queryset(self):
        return get_user_comments(self.request.user)

    def perform_update(self, serializer):
        comment = self.get_object()

        updated = update_comment(
            comment=comment,
            user=self.request.user,
            content=serializer.validated_data.get(
                'content',
                comment.content
            )
        )

        serializer.instance = updated

    def perform_destroy(self, instance):
        delete_comment(
            comment=instance,
            user=self.request.user
        )