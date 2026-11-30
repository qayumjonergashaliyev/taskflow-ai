from rest_framework import serializers
from .models import Attachment


class AttachmentSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.CharField(
        source='uploaded_by.username',
        read_only=True
    )

    class Meta:
        model = Attachment
        fields = [
            'id',
            'task',
            'uploaded_by',
            'uploaded_by_username',
            'file',
            'original_name',
            'file_size',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'uploaded_by',
            'uploaded_by_username',
            'original_name',
            'file_size',
            'created_at',
        ]