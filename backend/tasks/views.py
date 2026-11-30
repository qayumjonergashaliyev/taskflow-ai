from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied

from .models import Task
from .serializers import TaskSerializer, TaskStatusSerializer
from .selectors import get_user_tasks, get_task_by_id
from .filters import filter_tasks
from .permissions import IsTaskWorkspaceMember, CanDeleteTask
from .services import (
    create_task,
    update_task,
    change_task_status,
)
from rest_framework.pagination import PageNumberPagination

class TaskPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class TaskListCreateView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = TaskPagination

    def get_queryset(self):
        queryset = get_user_tasks(self.request.user)
        return filter_tasks(queryset, self.request.query_params)

    def perform_create(self, serializer):
        task = create_task(
            user=self.request.user,
            validated_data=serializer.validated_data
        )
        self.created_task = task

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        self.perform_create(serializer)

        output = self.get_serializer(self.created_task)
        return Response(output.data, status=status.HTTP_201_CREATED)


class TaskDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsTaskWorkspaceMember]

    def get_queryset(self):
        return get_user_tasks(self.request.user)

    def perform_update(self, serializer):
        update_task(
            task=self.get_object(),
            user=self.request.user,
            validated_data=serializer.validated_data
        )

    def get_permissions(self):
        permissions = super().get_permissions()

        if self.request.method == 'DELETE':
            permissions.append(CanDeleteTask())

        return permissions


class TaskStatusUpdateView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsTaskWorkspaceMember
    ]

    def patch(self, request, pk):
        task = get_task_by_id(request.user, pk)

        if not task:
            return Response(
                {'detail': 'Task not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        self.check_object_permissions(request, task)

        serializer = TaskStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task = change_task_status(
            task=task,
            new_status=serializer.validated_data['status']
        )

        return Response(TaskSerializer(task).data)


class TaskPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100