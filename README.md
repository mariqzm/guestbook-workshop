# Guestbook — DevOps Capstone

[![CI/CD](https://github.com/mariqzm/guestbook-workshop/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/mariqzm/guestbook-workshop/actions)

Учебная гостевая книга на FastAPI и PostgreSQL.
Проект создан на основе шаблона воркшопа Хекслет.

Исходное задание воркшопа: [TASK.md](TASK.md).

## Технологический стек

- Python 3.12
- FastAPI и Uvicorn
- PostgreSQL 16
- uv
- pydantic-settings
- Docker и Docker Compose
- Ruff и pytest
- GitHub Actions
- GitHub Container Registry (GHCR)

## Архитектура

```mermaid
flowchart LR
    Client -->|HTTP 8000| App[FastAPI]
    App -->|db:5432| DB[PostgreSQL]
    DB --> Volume[(pgdata)]
```

Приложение и база данных работают в отдельных контейнерах.
Подключение к PostgreSQL выполняется по DNS-имени db.
Наружу проброшен только порт приложения.
Данные PostgreSQL хранятся в постоянном volume pgdata.

## Модуль 1. Контейнеризация и конфигурация

- Зависимости управляются через uv.
- Версия Python закреплена в .python-version.
- Версии зависимостей зафиксированы в uv.lock.
- Dockerfile использует кэширование слоя зависимостей.
- Приложение слушает 0.0.0.0:8000.
- Конфигурация реализована через pydantic-settings.
- Секреты хранятся в .env, исключённом из Git.
- В репозитории находится шаблон .env.example.
- .dockerignore исключает .env, .git и .venv.
- PostgreSQL имеет healthcheck через pg_isready.
- Приложение запускается после готовности базы данных.
- Volume pgdata обеспечивает сохранность данных.

## Локальный запуск

Необходим установленный и запущенный Docker
с поддержкой Docker Compose.

```bash
git clone https://github.com/mariqzm/guestbook-workshop.git
cd guestbook-workshop
cp .env.example .env
```

Заполнить переменные окружения в .env.
Не использовать пароль из шаблона в реальной среде.

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
```

Документация API: http://localhost:8000/docs

Проверка доступности:

```bash
curl -fsS http://localhost:8000/health
```

Остановка с сохранением данных:

```bash
docker compose down
```

## API

| Метод | Путь | Описание |
|---|---|---|
| GET | / | Приветственное сообщение |
| GET | /health | Проверка доступности приложения |
| GET | /messages | Список сообщений |
| POST | /messages | Создание сообщения |

Пример создания сообщения:

```bash
curl -X POST http://localhost:8000/messages \
  -H 'Content-Type: application/json' \
  -d '{"author":"Мария","text":"Привет, гостевая книга!"}'
```

## Модуль 2. CI/CD

Workflow: .github/workflows/ci-cd.yml.

```mermaid
flowchart TD
    A[Push / Pull Request] --> B[Ruff]
    B --> C[pytest]
    C --> D{Проверки успешны?}
    D -->|Нет| E[Публикация заблокирована]
    D -->|Да| F{Main или релизный тег?}
    F -->|Нет| G[Только CI]
    F -->|Да| H[Сборка Docker-образа]
    H --> I[Публикация в GHCR]
```

CI запускается при push и pull request.

CD выполняется только после успешного задания check.
При push в main публикуется тег latest.
При push релизного тега публикуется версионный образ.
Релизный тег проверяется на соответствие формату vX.Y.Z
и принадлежность коммита истории main.

Образы собираются для linux/amd64 и linux/arm64.

### Локальные проверки

Необходим установленный uv.

```bash
uv sync --locked
uv run ruff check .
uv run python -m pytest -v
```

Тесты проверяют главную страницу, health endpoint
и валидацию входных данных.
Работа с PostgreSQL дополнительно проверена вручную.

### Опубликованные образы

Registry: ghcr.io/mariqzm/guestbook-workshop

| Тег | Назначение |
|---|---|
| latest | Последняя сборка из main |
| v1.0.0 | Исходный стабильный релиз |
| v1.1.0 | Обновлённый релиз |

- [GitHub Actions](https://github.com/mariqzm/guestbook-workshop/actions)
- [GitHub Packages](https://github.com/mariqzm/guestbook-workshop/pkgs/container/guestbook-workshop)
- [История изменений](CHANGELOG.md)

## Модуль 3. Deploy и Rollback

Для развёртывания используется compose.prod.yaml.
Он заменяет локальную сборку приложения готовым
версионным образом из GHCR.

### Первоначальное развёртывание

После создания и настройки .env:

```bash
APP_VERSION=v1.0.0 docker compose -f compose.yaml -f compose.prod.yaml pull
APP_VERSION=v1.0.0 docker compose -f compose.yaml -f compose.prod.yaml up -d --no-build
```

### Обновление до v1.1.0

```bash
docker pull ghcr.io/mariqzm/guestbook-workshop:v1.1.0
APP_VERSION=v1.1.0 docker compose -f compose.yaml -f compose.prod.yaml up -d --no-deps --no-build app
```

### Rollback до v1.0.0

```bash
docker pull ghcr.io/mariqzm/guestbook-workshop:v1.0.0
APP_VERSION=v1.0.0 docker compose -f compose.yaml -f compose.prod.yaml up -d --no-deps --no-build app
```

При обновлении и откате заменяется только контейнер
приложения. PostgreSQL и его volume сохраняются.

Возможен кратковременный перерыв в доступности API
при замене контейнера.

## Результаты проверки

Дата: 17.12.2026.
Среда: macOS, Docker Desktop, ARM64.

| Проверка | Результат |
|---|---|
| Ruff | All checks passed |
| pytest | 3 passed |
| GitHub Actions | 7 успешных запусков |
| Публикация образов | latest, v1.0.0, v1.1.0 |
| Deploy v1.0.0 | Успешно |
| Deploy v1.1.0 | Успешно |
| Rollback v1.0.0 | Успешно |
| Доступность API после deploy и rollback | OK |
| Количество сообщений до обновления | 8 |
| Количество сообщений после обновления | 8 |
| Количество сообщений после rollback | 8 |
| Потеря данных | 0 |

Ответы GET /messages до обновления, после обновления
и после rollback сравнены командой cmp.

Результаты: DATA OK и ROLLBACK DATA OK.

Схема базы данных между релизами не изменялась,
поэтому сохранена обратная совместимость.

## Эксплуатация

Подробные инструкции по развёртыванию, диагностике
и восстановлению: [RUNBOOK.md](RUNBOOK.md).

## Инженерные решения

Для развёртывания используются конкретные версионные
теги вместо latest. Это позволяет воспроизводимо
выбирать релиз и выполнять rollback без пересборки.

Приложение отделено от базы данных, а данные вынесены
в постоянный volume. Благодаря этому замена контейнера
приложения не приводит к потере сообщений.
