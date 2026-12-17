# RUNBOOK — Guestbook

## 1. Назначение

Инструкция по развёртыванию, обновлению, откату
и диагностике сервиса Guestbook.

Registry: ghcr.io/mariqzm/guestbook-workshop

Рабочие версии: v1.0.0 и v1.1.0.

## 2. Предварительные требования

- Docker и Docker Compose с поддержкой !reset.
- Запущенный Docker Engine.
- Доступ к GitHub и GHCR.
- Свободный порт 8000.
- Настроенный файл .env.

```bash
git clone https://github.com/mariqzm/guestbook-workshop.git
cd guestbook-workshop
cp .env.example .env
```

Команда копирования .env.example выполняется только
при первоначальной настройке.

Заполнить параметры PostgreSQL в .env.
Не публиковать реальные пароли в Git.

Проверить конфигурацию:

```bash
docker compose config --quiet
```

## 3. Первоначальное развёртывание

```bash
APP_VERSION=v1.0.0 docker compose -f compose.yaml -f compose.prod.yaml pull
APP_VERSION=v1.0.0 docker compose -f compose.yaml -f compose.prod.yaml up -d --no-build
```

Проверить состояние:

```bash
docker compose ps
curl -fsS http://localhost:8000/
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/messages
```

Критерии успешного запуска:

- Контейнер app имеет статус Up.
- PostgreSQL имеет статус healthy.
- Health endpoint возвращает {"status":"ok"}.
- GET /messages возвращает список сообщений.

## 4. Подготовка к обновлению

Проверить текущую версию и состояние контейнеров:

```bash
docker compose ps
```

Создать контрольную запись:

```bash
curl -fsS -X POST http://localhost:8000/messages -H 'Content-Type: application/json' -d '{"author":"Operator","text":"Deploy and rollback verification"}'
```

Сохранить исходное состояние сообщений:

```bash
curl -fsS http://localhost:8000/messages -o /tmp/guestbook-before.json
```

Этот файл используется для проверки сохранности данных,
но не заменяет полноценную резервную копию PostgreSQL.

Проверить успешное завершение CI/CD и наличие нового
версионного образа в GHCR.

## 5. Deploy новой версии

Скачать образ:

```bash
docker pull ghcr.io/mariqzm/guestbook-workshop:v1.1.0
```

Обновить только приложение:

```bash
APP_VERSION=v1.1.0 docker compose -f compose.yaml -f compose.prod.yaml up -d --no-deps --no-build app
```

Проверить результат:

```bash
docker compose ps
curl -fsS http://localhost:8000/
curl -fsS http://localhost:8000/health
```

Ожидаемое приветствие:
Добро пожаловать в обновлённую гостевую книгу!

Проверить сохранность сообщений:

```bash
curl -fsS http://localhost:8000/messages -o /tmp/guestbook-after-deploy.json
cmp /tmp/guestbook-before.json /tmp/guestbook-after-deploy.json && echo "DATA OK"
```

Сравнение выполняется при отсутствии параллельной
записи новых сообщений другими пользователями.

При ошибке запуска, недоступности API или нарушении
работоспособности перейти к процедуре rollback.

## 6. Rollback

Скачать предыдущую стабильную версию:

```bash
docker pull ghcr.io/mariqzm/guestbook-workshop:v1.0.0
```

Выполнить откат:

```bash
APP_VERSION=v1.0.0 docker compose -f compose.yaml -f compose.prod.yaml up -d --no-deps --no-build app
```

Проверить результат:

```bash
docker compose ps
curl -fsS http://localhost:8000/
curl -fsS http://localhost:8000/health
```

Ожидаемое приветствие:
Добро пожаловать в гостевую книгу!

Проверить данные:

```bash
curl -fsS http://localhost:8000/messages -o /tmp/guestbook-after-rollback.json
cmp /tmp/guestbook-before.json /tmp/guestbook-after-rollback.json && echo "ROLLBACK DATA OK"
```

Критерии успешного отката:

- Запущен образ v1.0.0.
- API доступен.
- PostgreSQL работает.
- Контрольная запись сохранена.
- Данные совпадают с исходным состоянием.

## 7. Диагностика

### Приложение не отвечает

```bash
docker compose ps -a
docker compose logs --tail=100 app
```

Проверить ошибки запуска, подключения к базе
и доступность порта 8000.

### PostgreSQL недоступен

```bash
docker compose logs --tail=100 db
docker compose ps
```

Проверить healthcheck и параметры подключения в .env.
Не удалять volume для устранения ошибки.

### Docker Engine недоступен

На macOS запустить Docker Desktop:

```bash
open -a Docker
```

Проверить готовность Docker:

```bash
docker info
```

### Ошибка скачивания образа

Проверить наличие нужного тега в GitHub Packages,
доступ к сети и права доступа к GHCR.

### Ошибка CI/CD

Открыть GitHub Actions и изучить логи задания check.

Воспроизвести проверки локально:

```bash
uv sync --locked
uv run ruff check .
uv run python -m pytest -v
```

Публикация образа не должна выполняться
при неуспешном CI.

## 8. Резервное копирование

Создание логической резервной копии PostgreSQL:

```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > guestbook-backup.sql
```

Хранить резервные копии вне репозитория
в защищённом месте.

Восстановление из резервной копии требует отдельной
проверенной процедуры и не входит в обычный rollback.

## 9. Правила безопасности

- Не публиковать .env и реальные пароли.
- Не использовать latest для контролируемого rollback.
- Не удалять volume pgdata при обновлении.
- Не выполнять docker compose down -v.
- Не изменять схему БД несовместимым способом.
- Проверять API и данные после каждого развёртывания.

Остановка сервиса с сохранением данных:

```bash
docker compose down
```

## 10. Результаты практической проверки

Дата: 17.12.2026.
Среда: macOS, Docker Desktop, ARM64.

| Этап | Версия | API | Сообщения |
|---|---|---|---|
| До обновления | v1.0.0 | OK | 8 |
| После deploy | v1.1.0 | OK | 8 |
| После rollback | v1.0.0 | OK | 8 |

Результат сравнения после deploy: DATA OK.
Результат сравнения после rollback: ROLLBACK DATA OK.

PostgreSQL не перезапускался.
Схема базы данных между релизами не изменялась.
Потеря сообщений: 0.

## 11. Ограничения

Развёртывание проверено в локальной среде Docker Desktop.

При замене единственного контейнера приложения
возможна кратковременная недоступность API.
Zero-downtime deployment не реализован.

Health endpoint проверяет доступность приложения.
Работа с базой дополнительно проверяется через /messages.

Резервное копирование и восстановление не проверялись
в рамках эксперимента deploy и rollback.
