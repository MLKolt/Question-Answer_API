from rest_framework.permissions import BasePermission


class IsQuestionOwner(BasePermission):
    """Доступ на удаление только для владельца вопроса"""

    message = "Только автор может удалить вопрос!"

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        return bool(
            getattr(user, "is_authenticated", False) and obj.owner_id == user.id
        )


class IsAnswerOwner(BasePermission):
    """Доступ на удаление только для владельца ответа"""

    message = "Только автор может удалить ответ!"

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        return bool(getattr(user, "is_authenticated", False) and obj.user_id == user.id)
