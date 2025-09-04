from django.urls import path
from rest_framework_simplejwt.views import (TokenObtainPairView,
                                            TokenRefreshView)

from .views import (AnswerCreateAPIView, AnswerRetrieveDestroyAPIView,
                    LogoutAPIView, QuestionListCreateAPIView,
                    QuestionRetrieveDestroyAPIView, RegisterAPIView)

urlpatterns = [
    path(
        "questions/", QuestionListCreateAPIView.as_view(), name="question-list-create"
    ),
    path(
        "questions/<int:pk>/",
        QuestionRetrieveDestroyAPIView.as_view(),
        name="question-retrieve-destroy",
    ),
    path(
        "questions/<int:pk>/answer/",
        AnswerCreateAPIView.as_view(),
        name="answer-create",
    ),
    path(
        "answers/<int:pk>/",
        AnswerRetrieveDestroyAPIView.as_view(),
        name="answer-retrieve-destroy",
    ),
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("token/", TokenObtainPairView.as_view(), name="token-access"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("logout/", LogoutAPIView.as_view(), name="blacklist"),
]
