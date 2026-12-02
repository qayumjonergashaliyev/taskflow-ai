from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .services import get_analytics_overview
from .serializers import AnalyticsOverviewSerializer


class AnalyticsOverviewView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AnalyticsOverviewSerializer

    def get(self, request, *args, **kwargs):
        workspace_id = request.query_params.get('workspace_id')

        if workspace_id is not None:
            try:
                workspace_id = int(workspace_id)
                if workspace_id <= 0:
                    raise ValueError
            except (TypeError, ValueError):
                from rest_framework.exceptions import ValidationError
                raise ValidationError({
                    'workspace_id': 'A valid positive integer is required.'
                })

        data = get_analytics_overview(
            user=request.user,
            workspace_id=workspace_id
        )

        serializer = self.get_serializer(data)
        return Response(serializer.data)
