
from rest_framework import serializers
from .models import (
    AIConversation,
    AIMessage,
    AIUsage,
    AIPlan,
    AIActionLog,
)


class AIConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIConversation
        fields = ['id', 'title', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class AIMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIMessage
        content = serializers.CharField(
            max_length=10000,
            trim_whitespace=True
        )
        fields = ['id', 'role', 'content', 'created_at']
        read_only_fields = ['id', 'role', 'created_at']


class AIUsageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIUsage
        fields = [
            'id',
            'model_name',
            'prompt_tokens',
            'completion_tokens',
            'total_tokens',
            'created_at',
        ]
        read_only_fields = fields


class AIPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIPlan
        fields = [
            'id',
            'title',
            'description',
            'actions',
            'status',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'status',
            'created_at',
            'updated_at',
        ]


class AIActionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIActionLog
        fields = [
            'id',
            'action_type',
            'input_data',
            'output_data',
            'status',
            'error_message',
            'created_at',
        ]
        read_only_fields = fields