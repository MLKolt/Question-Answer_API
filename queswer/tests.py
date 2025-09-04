from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from .models import Answer, Question

User = get_user_model()


class QueswerTests(TestCase):
    """Тесты эндпоинтов приложения queswer"""

    def setUp(self):
        """Исходные данные"""
        # Задаём пользователей
        self.u1 = User.objects.create_user(username="u1", password="u1password")
        self.u2 = User.objects.create_user(username="u2", password="u2password")

        # Неавторизованный клиент
        self.client = APIClient()
        # Токен для u1
        token_response = self.client.post(
            reverse("token-access"),
            {"username": "u1", "password": "u1password"},
            format="json",
        )
        # Тест создания access-токена
        self.assertEqual(token_response.status_code, status.HTTP_200_OK)

        self.u1_token_access = token_response.data["access"]
        self.u1_token_refresh = token_response.data["refresh"]

        # Создаём авторизированного пользователя
        self.auth = APIClient()
        self.auth.credentials(HTTP_AUTHORIZATION=f"Bearer {self.u1_token_access}")

    def test_register(self):
        """Тест регистрации"""

        resp = self.client.post(
            reverse("register"),
            {"username": "u3", "password": "u3password"},
            format="json",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="u3").exists())

    def test_token_refresh(self):
        """Тест refresh-токена"""

        resp = self.client.post(
            reverse("token-refresh"), {"refresh": self.u1_token_refresh}
        )

        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("access", resp.data)

    def test_questions_list_open_and_pagination(self):
        """Тест вывода списка вопросов"""

        Question.objects.bulk_create(
            [Question(owner=self.u1, text=f"Вопрос №{i}") for i in range(5)]
        )
        url = reverse("question-list-create")

        resp1 = self.client.get(url)
        self.assertEqual(resp1.status_code, status.HTTP_200_OK)

    def test_create_question_no_auth(self):
        """Тест создания вопроса неавторизованным пользователем"""

        url = reverse("question-list-create")
        resp = self.client.post(url, {"text": "Вопрос №0"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_question_auth(self):
        """Тест создания вопроса авторизованным пользователем"""

        url = reverse("question-list-create")
        resp = self.auth.post(url, {"text": "Вопрос №0"}, format="json")

        # Проверка создания
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

        # Проверка привязки пользователя
        question_id = resp.data["id"]
        question = Question.objects.get(id=question_id)
        self.assertEqual(question.owner_id, self.u1.id)

    def test_create_question_reject_blank(self):
        """Тест на создание некорректного вопроса"""

        url = reverse("question-list-create")
        resp1 = self.auth.post(url, {"text": "   "}, format="json")
        self.assertEqual(resp1.status_code, status.HTTP_400_BAD_REQUEST)
        resp2 = self.auth.post(url, {"text": ""}, format="json")
        self.assertEqual(resp2.status_code, status.HTTP_400_BAD_REQUEST)

    def test_question_detail_includes_answers(self):
        """Тест детального представления вопроса"""

        question = Question.objects.create(owner=self.u1, text="Вопрос №0")
        Answer.objects.create(question=question, user=self.u1, text="Ответ №1")
        Answer.objects.create(question=question, user=self.u1, text="Ответ №2")

        # Детальное представление вопроса
        url = reverse("question-retrieve-destroy", kwargs={"pk": question.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

        # Вложенные ответы
        body = resp.json()
        self.assertEqual(body["id"], question.id)
        self.assertEqual(
            [answer["text"] for answer in body["answers"]], ["Ответ №1", "Ответ №2"]
        )

    def test_delete_question_only_owner(self):
        """Тест удаления вопроса"""

        question = Question.objects.create(owner=self.u1, text="Вопрос №0")
        url = reverse("question-retrieve-destroy", kwargs={"pk": question.id})

        # Удаление не владельцем
        token_response = self.client.post(  # Токен для u2
            reverse("token-access"),
            {"username": "u2", "password": "u2password"},
            format="json",
        )
        self.u2_token_access = token_response.data["access"]
        user = APIClient()
        user.credentials(HTTP_AUTHORIZATION=f"Bearer {self.u2_token_access}")
        self.assertEqual(user.delete(url).status_code, status.HTTP_403_FORBIDDEN)

        # Удаление владельцем
        self.assertEqual(self.auth.delete(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Question.objects.filter(id=question.id).exists())

    def test_create_answer_no_auth(self):
        """Тест на создание ответа неавторизованным пользователем"""

        question = Question.objects.create(owner=self.u1, text="Вопрос №0")
        url = reverse("answer-create", kwargs={"pk": question.id})
        resp = self.client.post(url, {"text": "Ответ"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_answer_no_question(self):
        """Тест на создание ответа на несуществующий вопрос"""

        url = reverse("answer-create", kwargs={"pk": 100})
        resp = self.auth.post(url, {"text": "Ответ"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_answer(self):
        """Корректное создание ответа авторизованным пользователем"""

        question = Question.objects.create(owner=self.u1, text="Вопрос #0")
        url = reverse("answer-create", kwargs={"pk": question.id})

        # Создание одного ответа
        resp1 = self.auth.post(url, {"text": "Ответ №1"}, format="json")
        self.assertEqual(resp1.status_code, status.HTTP_201_CREATED)
        answer_id = resp1.data["id"]
        answer = Answer.objects.get(id=answer_id)
        self.assertEqual(answer.user_id, self.u1.id)
        self.assertEqual(answer.question_id, question.id)

        # Создание другого ответа
        resp2 = self.auth.post(url, {"text": "Ответ №2"}, format="json")
        self.assertEqual(resp2.status_code, status.HTTP_201_CREATED)

    def test_answer_detail_and_delete_permissions(self):
        """Тест на детальное представление ответа / удаление ответа"""

        question = Question.objects.create(owner=self.u1, text="Вопрос №0")
        answer = Answer.objects.create(question=question, user=self.u1, text="Ответ №1")

        # Детальное представление для любого пользователя
        url = reverse("answer-retrieve-destroy", kwargs={"pk": answer.id})
        self.assertEqual(self.client.get(url).status_code, status.HTTP_200_OK)

        # Попытка удаления другим пользователем
        token_response = self.client.post(  # Токен для u2
            reverse("token-access"),
            {"username": "u2", "password": "u2password"},
            format="json",
        )
        self.u2_token_access = token_response.data["access"]
        user = APIClient()
        user.credentials(HTTP_AUTHORIZATION=f"Bearer {self.u2_token_access}")
        self.assertEqual(user.delete(url).status_code, status.HTTP_403_FORBIDDEN)

        # Удаление вопроса тем же пользователем
        self.assertEqual(self.auth.delete(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Answer.objects.filter(id=answer.id).exists())
