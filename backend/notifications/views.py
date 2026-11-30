
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from .models import Notification
from .serializers import NotificationSerializer
from .selectors import (
    get_user_notifications,
    get_unread_notifications,
)
from .services import (
    mark_notification_as_read,
    mark_all_notifications_as_read,
    delete_notification,
)


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_user_notifications(self.request.user)


class UnreadNotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_unread_notifications(self.request.user)


class MarkNotificationReadView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        notification = mark_notification_as_read(
            user=request.user,
            notification_id=pk
        )

        serializer = NotificationSerializer(notification)
        return Response(serializer.data)


class MarkAllNotificationsReadView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        updated_count = mark_all_notifications_as_read(
            user=request.user
        )

        return Response({
            'message': 'All notifications marked as read.',
            'updated_count': updated_count
        })


class NotificationDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        delete_notification(
            user=request.user,
            notification_id=pk
        )

        return Response(status=status.HTTP_204_NO_CONTENT)
