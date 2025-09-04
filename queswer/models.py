from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models

User = get_user_model()


def validate_non_empty_text(value: str):
    """Валидация на пустые или пробельные строки"""
    if not value or not value.strip():
        raise ValidationError("Пустой текст!")


class Question(models.Model):
    """Модель вопросов"""

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField(validators=[validate_non_empty_text])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Вопрос"
        verbose_name_plural = "Вопросы"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["-created_at"])]

    def __str__(self) -> str:
        return f"Вопрос №{self.pk}"


class Answer(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="answers"
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="answers")
    text = models.TextField(validators=[validate_non_empty_text])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ответ"
        verbose_name_plural = "Ответы"
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["question", "created_at"]),
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self) -> str:
        return (
            f"Ответ №{self.pk} пользователя {self.user} на вопрос №{self.question_id}"
        )
