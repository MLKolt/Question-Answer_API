from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Answer, Question

User = get_user_model()


class QuestionCreateSerializer(serializers.ModelSerializer):
    """Сериализатор создания вопроса"""

    owner_name = serializers.CharField(source="owner.get_username", read_only=True)

    class Meta:
        model = Question
        fields = ("id", "text", "created_at", "owner_name")
        read_only_fields = ("id", "created_at", "owner_name")


class QuestionListSerializer(serializers.ModelSerializer):
    """Сериалайзер списка вопросов"""

    owner_name = serializers.CharField(source="owner.get_username", read_only=True)

    class Meta:
        model = Question
        fields = ("id", "text", "created_at", "owner_name")


class AnswerReadSerializer(serializers.ModelSerializer):
    """Вложенное представление ответа внутри детального представления вопроса"""

    username = serializers.CharField(source="user.get_username", read_only=True)

    class Meta:
        model = Answer
        fields = ("id", "username", "text", "created_at")


class QuestionDetailSerializer(serializers.ModelSerializer):
    """Детальное представление вопроса"""

    owner_name = serializers.CharField(source="owner.get_username", read_only=True)
    answers = AnswerReadSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ("id", "text", "created_at", "owner_name", "answers")


class AnswerSerializer(serializers.ModelSerializer):
    """Создание / Детальное представление ответа"""

    user_name = serializers.CharField(source="user.get_username", read_only=True)

    class Meta:
        model = Answer
        fields = ("id", "question_id", "text", "created_at", "user_name")


class RegisterSerializer(serializers.ModelSerializer):
    """Сериализатор регистрации"""

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "password"]

    def create(self, validated_data):
        return User.objects.create_user(
            **validated_data
        )  # Автоматом хешируем пароль и активируем пользователя
