from django.contrib import admin
from .models import (
    AIConversation,
    AIMessage,
    AIUsage,
    AIPlan,
    AIActionLog,
)


admin.site.register(AIConversation)
admin.site.register(AIMessage)
admin.site.register(AIUsage)
admin.site.register(AIPlan)
admin.site.register(AIActionLog)
