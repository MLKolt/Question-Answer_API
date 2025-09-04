from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.generics import (CreateAPIView, ListCreateAPIView,
                                     RetrieveDestroyAPIView)
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Answer, Question
from .permissions import IsAnswerOwner, IsQuestionOwner
from .serializers import (AnswerSerializer, QuestionCreateSerializer,
                          QuestionDetailSerializer, QuestionListSerializer,
                          RegisterSerializer)


class LogoutAPIView(APIView):
    """Принудительная отмена refresh-токена (выход)"""

    def post(self, request):
        try:
            refresh = request.data["refresh"]
            token = RefreshToken(refresh)
            token.blacklist()
            return Response(status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response(status=status.HTTP_400_BAD_REQUEST)


class RegisterAPIView(APIView):
    """Эндпоинт регистрации"""

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Регистрация прошла успешно."}, status=status.HTTP_201_CREATED
        )


class QuestionListCreateAPIView(ListCreateAPIView):
    """Создание (POST) / Список (GET) вопросов пользователя"""

    queryset = Question.objects.all().select_related("owner")
    ordering_fields = ["created_at", "id"]
    ordering = ["-created_at"]

    def get_permissions(self):
        # Выбираем права в зависимости от запроса
        return [IsAuthenticated()] if self.request.method == "POST" else [AllowAny()]

    def get_serializer_class(self):
        # Выбираем сериализатор в зависимости от запроса
        return (
            QuestionCreateSerializer
            if self.request.method == "POST"
            else QuestionListSerializer
        )

    def perform_create(self, serializer):
        # Привязка POST-запроса к пользователю
        serializer.save(owner=self.request.user)


class QuestionRetrieveDestroyAPIView(RetrieveDestroyAPIView):
    """Детальное представление (GET) / Удаление (DELETE) вопроса"""

    queryset = (
        Question.objects.all().select_related("owner").prefetch_related("answers")
    )
    serializer_class = QuestionDetailSerializer

    def get_permissions(self):
        # Выбираем права в зависимости от запроса
        return (
            [IsAuthenticated(), IsQuestionOwner()]
            if self.request.method == "DELETE"
            else [AllowAny()]
        )


class AnswerCreateAPIView(CreateAPIView):
    """Создание ответа (POST)"""

    queryset = Answer.objects.all()
    serializer_class = AnswerSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        question = get_object_or_404(Question, pk=self.kwargs["pk"])
        serializer.save(question=question, user=self.request.user)


class AnswerRetrieveDestroyAPIView(RetrieveDestroyAPIView):
    """Детальное представление (GET) / Удаление (DELETE) ответа"""

    queryset = Answer.objects.all().select_related("question", "user")
    serializer_class = AnswerSerializer

    def get_permissions(self):
        # Выбираем права в зависимости от запроса
        return (
            [IsAuthenticated(), IsAnswerOwner()]
            if self.request.method == "DELETE"
            else [AllowAny()]
        )
