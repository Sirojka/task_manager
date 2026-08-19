# Task Manager API

REST API для управления задачами.

## Функционал

- Регистрация пользователей и аутентификация с помощью JWT токенов;
- Хэширование паролей с помощью библиотеки Argon2;
- Задачи: создание, чтение, обновление, удаление, назначение пользователю маркировка о выполнении;
- Комментарии к задачам: создание, чтение, удаление;
- Контроль доступа к задачам и комментариям;
- Автоматическая документация API в форматах Swagger и ReDoc;
- SQLite в качестве базы данных (для ускорения разработки и уменьшения количества контейнеров и настроек);
- Миграции БД с помощью Alembic;
- Автоматические тесты при помощи pytest;
- Поддержка Docker и Docker Compose;
- Управление зависимостями при помощи uv.

## Технологии

- Python 3.12
- FastAPI
- SQLAlchemy 2
- Pydantic 2
- Pydantic Settings
- PyJWT
- pwdlib + Argon2
- uvicorn
- SQLite
- Alembic
- pytest
- Docker + Docker Compose
- uv

## Требования для запуска

Для Docker-based startup:

- Docker + Docker Compose

Для локального запуска:

- Python 3.12
- uv

## Настройка конфигурации для запуска

Клонировать данный репозиторий и зайти в корень проекта. Создать файл `.env` используя файл `.env.example` в качестве шаблона.

Пример:

```dotenv
DATABASE_URL=sqlite:///./data/task_manager.db

JWT_SECRET_KEY=change-me-please
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Для реального развертывания настоятельно рекомендуется заменить `JWT_SECRET_KEY` безопасно сгенерированным случайным значением.

`.env` файл исключен из version control.

## Запуск при помощи Docker Compose

Создайте образ и запустите приложение, выполнив корне проекта:

```bash
docker compose up --build -d
```

Миграции БД автоматически выполнятся при старте контейнера. Alembic будет запущен до старта Uvicorn, после чего инициализируется новая БД или к существующей БД добавятся последние миграции.

Проверить статус контейнера:

```bash
docker compose ps
```

Просмотр логов:

```bash
docker compose logs -f app
```

БД SQLite на хосте хранится в папке (если в `.env` файле задана следующая настройка `DATABASE_URL=sqlite:///./data/task_manager.db`):

```text
./data/task_manager.db
```

внутри контейнера БД монтируется в папку:

```text
/app/data/task_manager.db
```

Это позволяет не потерять БД при пересоздании контейнера.

## Документация API

После старта приложения автоматически сгенерированная документация будет доступна по следующим ссылкам:

### Swagger UI

`http://localhost:8000/docs`

### ReDoc

`http://localhost:8000/redoc`

## Health check приложения

В приложение интегрирован простейший эндпоинт для Health check:

```http
GET /health
```

Пример ответа:

```json
{
  "status": "ok"
}
```

## Аутентификация

Аутентификация пользователей реализована при помощи JWT bearer токенов.

### Регистрация пользователя

```http
POST /auth/register
Content-Type: application/json
```

Request:

```json
{
  "username": "elon.musk",
  "email": "elon.musk@example.com",
  "password": "password123"
}
```

### Логин пользователя

```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded
```

Form fields:

```text
username=elon.musk
password=password123
```

Пример ответа:

```json
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

Для доступа к защищенным эндпоинтам нужно использовать заголовок:

```http
Authorization: Bearer <access_token>
```

Просмотр текущего пользователя:

```http
GET /auth/me
```

## API пользователей

### Get users

```http
GET /users/
```

### Get a user

```http
GET /users/{user_id}
```

## API задач

### Create a task

```http
POST /tasks/
```

Пример запроса:

```json
{
  "title": "Prepare report",
  "description": "Prepare the monthly report",
  "due_date": null,
  "assignee_id": 2
}
```

Значение поля `creator_id` берется из JWT токена (в нем содержится `id` текущего пользователя), значение `assignee_id` задается опционально и может содержать `id` пользователя, которому назначена задача, либо `null`, если задача еще никому не назначена.

### Get all tasks

```http
GET /tasks/
```

### Get a task

```http
GET /tasks/{task_id}
```

### Update a task

```http
PATCH /tasks/{task_id}
```

Пример запроса:

```json
{
  "title": "Updated task title",
  "assignee_id": 3
}
```

Только создатель задачи может ее редактировать.

### Delete a task

```http
DELETE /tasks/{task_id}
```

Только создатель задачи может ее удалять.

### Complete a task

```http
POST /tasks/{task_id}/complete
```

Завершить задачу может ее создатель или пользователь, которому задача назначена.

## API комментариев

### Add a comment

```http
POST /tasks/{task_id}/comments/
```

Request:

```json
{
  "text": "The report is ready for review."
}
```

Значение поля `author_id` в комментарии берется из JWT токена (в нем содержится `id` текущего пользователя).

### Get task comments

```http
GET /tasks/{task_id}/comments/
```

### Delete a comment

```http
DELETE /tasks/{task_id}/comments/{comment_id}
```

Только создатель комментария может его удалять. Все комментарии к какой либо задаче удаляются при удалении этой задачи.

## Авторизация и права доступа (разделение на администраторов и рядовых пользователей не реализовывалось в рамках данной задачи)

Все операции API, кроме регистрации нового пользователя, доступны только аутентифицированным пользователям.

Для аутентификации используется JWT Bearer Token, который необходимо передавать в заголовке `Authorization`.

Незарегистрированный пользователь может только создать свою учётную запись через:

```http
POST /auth/register
```

Аутентифицированный пользователь может:

- просматривать список пользователей и информацию о конкретном пользователе;
- создавать задачи;
- просматривать список задач и отдельные задачи;
- назначать задачи другим зарегистрированным пользователям;
- редактировать созданные им задачи;
- удалять созданные им задачи;
- отмечать задачу как выполненную, если он является её создателем или назначенным исполнителем;
- добавлять комментарии к задачам;
- просматривать комментарии к задачам.

Удалять комментарий может только пользователь, который является его автором.

Редактировать или удалять задачу может только её создатель. Назначенный исполнитель не может изменять или удалять задачу, но может отметить её как выполненную.

Автор задачи определяется автоматически по JWT и не передаётся клиентом в запросе. Аналогично, автор комментария определяется по текущему аутентифицированному пользователю.

## Запуск тестов и тестирование

Для запуска тестов используется in-memory SQLite БД, что позволяет не затрагивать при тестах реальную БД приложения

Для запуска тестов выполните команду:

```bash
uv run pytest
```

Покрытие:

- user registration;
- user login with JWT authentication;
- invalid credentials;
- protected endpoints;
- task creation;
- task retrieval;
- task update;
- task deletion;
- task assignment;
- task completion;
- task permission checks;
- comment creation;
- comment retrieval;
- comment deletion;
- comment permission checks.

## Локальная разработка и запуск

Установить Python 3.12 и менеджер зависимостей uv, после чего сами зависимости:

```bash
uv sync
```

Запуск приложения локально:

```bash
uv run uvicorn app.main:app --reload
```

Запуск миграций:

```bash
uv run alembic upgrade head
```

Запуск тестов:

```bash
uv run pytest
```

## Пример типичного workflow

Типичный API workflow для работы с задачами:

```text
Регистрация пользователя -> Вход с использованием JWT токена -> Чтение списка пользователей (чтобы узнать id пользователя для назначения задачи) -> Создание задачи -> Назначение задачи пользователю -> Пользователь, которому назначена задача, просматривает задачу -> Добавляет комментарии -> Завершает задачу
```

## License

🄯 Copyleft 2026.
