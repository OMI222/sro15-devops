# User Request Management System

СРО №15 по дисциплине «Прикладные аспекты DevOps».

Вариант №3 — Информационная система управления заявками пользователей.

## Основные функции

- Регистрация заявок пользователей.
- Просмотр списка заявок.
- Поиск заявки по идентификатору.
- Изменение статуса заявки.
- Просмотр истории изменений.
- Проверка доступности сервиса.

## Используемые технологии

- Python 3.12
- FastAPI
- PostgreSQL 16
- Docker
- Docker Compose
- GitHub Actions
- Pytest

## Запуск приложения

Создать файл .env на основе .env.example и выполнить команду:

`docker compose up -d --build`

## Доступ к приложению

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Проверка доступности: http://localhost:8000/health

## Остановка приложения

`docker compose down`