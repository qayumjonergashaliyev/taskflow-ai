
from django.urls import path

from .views import (
    NotificationListView,
    UnreadNotificationListView,
    MarkNotificationReadView,
    MarkAllNotificationsReadView,
    NotificationDeleteView,
)

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification-list'),
    path('unread/', UnreadNotificationListView.as_view(), name='notification-unread'),
    path('read-all/', MarkAllNotificationsReadView.as_view(), name='notification-read-all'),
    path('<int:pk>/read/', MarkNotificationReadView.as_view(), name='notification-read'),
    path('<int:pk>/', NotificationDeleteView.as_view(), name='notification-delete'),
]
