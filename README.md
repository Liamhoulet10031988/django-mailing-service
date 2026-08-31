# Сервис управления рассылками

Учебный проект Skypro на Django. Сервис позволяет создавать получателей,
сообщения и рассылки, запускать отправку писем в разрешённый интервал времени
и хранить результаты каждой попытки в PostgreSQL.

## Возможности

- полный CRUD получателей, сообщений и рассылок;
- проверка даты начала и окончания рассылки;
- динамические статусы «Создана», «Запущена», «Завершена»;
- отправка одного письма каждому выбранному получателю через `send_mail()`;
- пакетное сохранение попыток через `bulk_create()`;
- запуск рассылки из интерфейса или командой `send_mailing`;
- общая статистика рассылок и уникальных получателей;
- статистика успешных и неуспешных попыток пользователя;
- регистрация с подтверждением email;
- вход, выход и восстановление пароля;
- разграничение прав владельца и менеджера;
- просмотр всех получателей и рассылок менеджером без права изменять чужие;
- блокировка пользователей и отключение рассылок менеджером;
- серверное кеширование в Redis;
- клиентское кеширование главной страницы через `Cache-Control`;
- локальные файлы Bootstrap 5.

## Структура проекта

```text
config/                  настройки Django и корневые маршруты
mailings/                модели, формы, сервис отправки, CBV и шаблоны
mailings/management/     команда ручного запуска рассылки
users/                   пользователь, регистрация, активация и роли
templates/               базовый шаблон и восстановление пароля
static/                  локальные CSS и JavaScript Bootstrap
.env.example             безопасный пример переменных окружения
pyproject.toml           зависимости Poetry
```

## Установка

```powershell
poetry install
```

Создайте PostgreSQL-базу `django_mailing_service`.

Создайте локальный `.env` по примеру `.env.example` и укажите собственные
данные PostgreSQL, Redis и SMTP. Настоящие пароли и `SECRET_KEY` не должны
попадать в Git.

```text
SECRET_KEY=your-secret-key
DEBUG=True
POSTGRES_DB=django_mailing_service
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
REDIS_URL=redis://127.0.0.1:6379/2
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=mail@example.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=mail@example.com
```

## Подготовка базы данных

```powershell
poetry run python manage.py migrate
poetry run python manage.py create_manager_group
poetry run python manage.py createsuperuser
```

Чтобы назначить роль менеджера, добавьте пользователя в группу `Менеджеры`
через административную панель.

## Запуск

Перед запуском сайта должен работать Redis:

```powershell
redis-cli ping
```

Ожидаемый ответ: `PONG`.

Запустите Django:

```powershell
poetry run python manage.py runserver
```

Главная страница: `http://127.0.0.1:8000/`.

## Ручной запуск рассылки

В интерфейсе откройте рассылку и нажмите «Запустить рассылку» либо выполните:

```powershell
poetry run python manage.py send_mailing 1
```

`1` — первичный ключ существующей рассылки. Отправка разрешена только между
её `start_time` и `end_time`, если менеджер не отключил рассылку.

## Проверка проекта

```powershell
poetry run python manage.py check
poetry run python manage.py makemigrations --check
poetry run flake8 users mailings config
poetry run isort --check-only users mailings config
```

Автоматические тесты и coverage не добавлялись, потому что в официальных
критериях этой курсовой они не требуются. Основные пользовательские сценарии
проверяются вручную через браузер, локальный SMTP/почтовый backend и команды
Django.
