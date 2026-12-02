
from rest_framework import serializers


class TaskStatisticsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    todo = serializers.IntegerField()
    in_progress = serializers.IntegerField()
    review = serializers.IntegerField()
    completed = serializers.IntegerField()


class ProjectStatisticsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    active = serializers.IntegerField()
    completed = serializers.IntegerField()
    archived = serializers.IntegerField()


class AnalyticsOverviewSerializer(serializers.Serializer):
    tasks = TaskStatisticsSerializer()
    projects = ProjectStatisticsSerializer()
    completion_rate = serializers.FloatField()
