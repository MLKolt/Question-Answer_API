from django.contrib import admin

from .models import Answer, Question


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "owner", "short_text", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "owner__username", "owner__email")

    def short_text(self, obj):
        return obj.text[:50] + "..." if len(obj.text) > 50 else obj.text


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ("id", "question_id", "user", "short_text", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "user__username", "question__text")

    def short_text(self, obj):
        return obj.text[:50] + "..." if len(obj.text) > 50 else obj.text
