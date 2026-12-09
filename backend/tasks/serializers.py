
from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):

    project_name = serializers.CharField(
        source='project.name',
        read_only=True
    )

    title = serializers.CharField(
        allow_blank=True,
        trim_whitespace=False
    )

    assigned_to_username = serializers.CharField(
        source='assigned_to.username',
        read_only=True,
        allow_null=True
    )

    created_by_username = serializers.CharField(
        source='created_by.username',
        read_only=True
    )

    class Meta:
        model = Task

        fields = [
            'id',
            'project',
            'project_name',
            'title',
            'description',
            'assigned_to',
            'assigned_to_username',
            'created_by',
            'created_by_username',
            'status',
            'priority',
            'due_date',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_by',
            'created_at',
            'updated_at',
        ]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                'Task title cannot be empty.'
            )
        return value.strip()

class TaskStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=Task.Status.choices
    )