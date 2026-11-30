from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .serializers import AttachmentSerializer
from .selectors import get_user_attachments
from .services import create_attachment, delete_attachment
from .permissions import IsAttachmentWorkspaceMember


class AttachmentListCreateView(generics.ListCreateAPIView):
    serializer_class = AttachmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = get_user_attachments(self.request.user)

        task_id = self.request.query_params.get('task')

        if task_id:
            queryset = queryset.filter(task_id=task_id)

        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        attachment = create_attachment(
            user=request.user,
            task_id=serializer.validated_data['task'].id,
            uploaded_file=serializer.validated_data['file'],
        )

        output = self.get_serializer(attachment)

        from rest_framework.response import Response
        from rest_framework import status

        return Response(
            output.data,
            status=status.HTTP_201_CREATED
        )


class AttachmentDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = AttachmentSerializer
    permission_classes = [
        IsAuthenticated,
        IsAttachmentWorkspaceMember,
    ]

    def get_queryset(self):
        return get_user_attachments(self.request.user)

    def perform_destroy(self, instance):
        delete_attachment(
            attachment=instance,
            user=self.request.user
        )