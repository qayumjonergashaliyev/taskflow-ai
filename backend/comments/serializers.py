from rest_framework import serializers
from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    author_username = serializers.CharField(
        source='author.username',
        read_only=True
    )

    content = serializers.CharField(
        allow_blank=True,
        trim_whitespace=False
    )

    class Meta:
        model = Comment
        fields = [
            'id',
            'task',
            'author',
            'author_username',
            'content',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'author',
            'author_username',
            'created_at',
            'updated_at',
        ]

    def validate_content(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                'Comment cannot be empty.'
            )

        if len(value) > 5000:
            raise serializers.ValidationError(
                'Comment cannot exceed 5000 characters.'
            )

        return value