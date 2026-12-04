from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError, APIException
from .ai_service import generate_ai_reply
from .models import AIConversation, AIMessage, AIPlan
from .serializers import (
    AIConversationSerializer,
    AIMessageSerializer,
    AIPlanSerializer,
    AIActionLogSerializer,
)
from .selectors import (
    get_user_conversations,
    get_conversation_by_id,
    get_conversation_messages,
    get_user_plans,
    get_user_action_logs,
    get_plan_action_logs,
)
from .services import (
    create_conversation,
    create_message,
    update_ai_plan_status,
    execute_ai_plan,
    generate_ai_plan,
)


class AIConversationListCreateView(generics.ListCreateAPIView):
    serializer_class = AIConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_user_conversations(self.request.user)

    def perform_create(self, serializer):
        conversation = create_conversation(
            user=self.request.user,
            title=serializer.validated_data.get(
                'title', 'New conversation'
            )
        )
        self.created_conversation = conversation

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        output = self.get_serializer(self.created_conversation)
        return Response(output.data, status=status.HTTP_201_CREATED)


class AIConversationMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_id):
        conversation = get_conversation_by_id(
            user=request.user,
            conversation_id=conversation_id
        )

        if conversation is None:
            return Response(
                {'detail': 'Conversation not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        messages = get_conversation_messages(
            user=request.user,
            conversation=conversation
        )

        serializer = AIMessageSerializer(messages, many=True)
        return Response(serializer.data)

    def post(self, request, conversation_id):
        serializer = AIMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_message = create_message(
            user=request.user,
            conversation_id=conversation_id,
            role=AIMessage.Role.USER,
            content=serializer.validated_data['content']
        )

        conversation = get_conversation_by_id(
            user=request.user,
            conversation_id=conversation_id
        )

        try:
            assistant_message = generate_ai_reply(
                conversation=conversation
            )
        except APIException:
            user_message.delete()
            raise

        return Response(
            {
                'user_message': AIMessageSerializer(user_message).data,
                'assistant_message': AIMessageSerializer(
                    assistant_message
                ).data,
            },
            status=status.HTTP_201_CREATED
        )


class AIPlanListView(generics.ListAPIView):
    serializer_class = AIPlanSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_user_plans(self.request.user)


class AIPlanActionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, plan_id, action):
        if action == 'execute':
            plan = execute_ai_plan(
                user=request.user,
                plan_id=plan_id,
            )
        else:
            actions = {
                'approve': AIPlan.Status.APPROVED,
                'reject': AIPlan.Status.REJECTED,
            }

            new_status = actions.get(action)

            if new_status is None:
                raise ValidationError('Invalid plan action.')

            plan = update_ai_plan_status(
                user=request.user,
                plan_id=plan_id,
                new_status=new_status,
            )

        serializer = AIPlanSerializer(plan)
        return Response(serializer.data, status=status.HTTP_200_OK)

class AIGeneratePlanView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, conversation_id):
        conversation = get_conversation_by_id(
            user=request.user,
            conversation_id=conversation_id,
        )

        if conversation is None:
            return Response(
                {'detail': 'Conversation not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        plan = generate_ai_plan(
            user=request.user,
            conversation_id=conversation_id,
        )

        serializer = AIPlanSerializer(plan)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )


class AIActionLogListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, plan_id=None):
        if plan_id is not None:
            logs = get_plan_action_logs(
                user=request.user,
                plan_id=plan_id,
            )
        else:
            logs = get_user_action_logs(request.user)

        serializer = AIActionLogSerializer(
            logs,
            many=True,
        )
        return Response(serializer.data)
