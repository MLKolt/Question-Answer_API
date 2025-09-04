# Question-Answer API

---

## Описание

С помощью данного приложения пользователь создавать вопросы и ответы к ним. Аналог форума.

Приложение обеспечивает следующую функциональность и особенности:
- Регистрация пользователя с помощью кастомного эндпоинта и аутентификация с помощью пары JWT-токенов.
- Обновление access-токена и принудительное добавление refresh-токена в Blacklist.
- Создание, удаление (только для авторизованных владельцев) и вывод информации о вопросе или ответе. 
- Вывод списка всех вопросов.
- Привязка вопросов и ответов к пользователям.
- Автоматическая Swagger-документация API с помощью drf-yasg.
- Покрытие тестами всех эндпоинтов проекта.
- Код соответствует стандарту PEP8.
- Переменные окружения выведены в отдельный файл. Для работы с ними используется библиотека dotenv.
- Для чистоты кода были использованы black, isort и flake8.
- Настроена Admin-панель.
- Запуск приложения в контейнере через docker-compose.

---

## Технологический стек
* Язык: Python 3.8+.
* Веб-фреймворк: Django 5+ (с использованием встроенной ORM и REST Framework).
* База данных: PostgreSQL (по умолчанию).
* Развёртывание: Docker + docker-compose.

---

## Установка и настройка
0) Предварительно необходимо настроить переменные окруженния.

1) Клонируем репозиторий:
```bash
git clone https://github.com/MLKolt/Question-Answer_API.git
```
2) Переходим в папку проекта и копируем туда свой .env файл (по умолчанию используется файл-пример .env_example).

3) Запускаем проект:
```bash
docker-compose --env-file <.название_env_файла> up --build
```

4) Создаём суперпользователя:
```bash
docker-compose exec web python manage.py createsuperuser
```

5) Тесты:
```bash
docker-compose exec web python manage.py test queswer
```

## Работа с приложением

1) Автоматическая документация:
```bash
#Swagger-UI:  
http://127.0.0.1:8000/swagger/
# ReDoc:  
http://127.0.0.1:8000/redoc/
```

2) Регистрация (POST):
```bash
http://127.0.0.1:8000/api/v1/register/
```
```bash
{
  "username": "<user_name>",
  "password": "<password>"
}
```

3) Получение пары токенов (POST):
```bash
http://127.0.0.1:8000/api/v1/token/
```
```bash
{
  "username": "<user_name>",
  "password": "<password>"
}
```

4) Обновление access-токена (POST):
```bash
http://127.0.0.1:8000/api/v1/token/refresh/
```
```bash
{
  "refresh": "<refresh_токен>"
}
```

5) Blacklist для актуального refresh-токена (POST):
```bash
http://127.0.0.1:8000/api/v1/logout/
```
```bash
{
  "refresh": "<refresh_токен>"
}
```

6) Создание вопроса (POST):
```bash
http://127.0.0.1:8000/api/v1/questions/
```
```bash
Authorization: Bearer <access_токен>
```

7) Детальная информация о вопросе (GET):
```bash
http://127.0.0.1:8000/api/v1/questions/<question_id>/
```

8) Список всех вопросов (GET):
```bash
http://127.0.0.1:8000/api/v1/questions/
```

9) Удаление вопроса (DELETE):
```bash
http://127.0.0.1:8000/api/v1/questions/<question_id>/
```
```bash
Authorization: Bearer <access_токен>
```

10) Создание ответа на вопрос (POST):
```bash
http://127.0.0.1:8000/api/v1/questions/<question_id>/answer/
```
```bash
Authorization: Bearer <access_токен>
```

11) Детальная информация об ответе (GET):
```bash
http://127.0.0.1:8000/api/v1/answers/<answers_id>/
```

12) Удаление ответа (DELETE):
```bash
http://127.0.0.1:8000/api/v1/answers/<answers_id>/
```
```bash
Authorization: Bearer <access_токен>
```
