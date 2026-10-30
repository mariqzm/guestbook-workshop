Исходное задание воркшопа — в [TASK.md](TASK.md).
Guestbook — учебная гостевая книга на FastAPI и PostgreSQL

Учебный сервис гостевой книги: можно оставить сообщение и получить список всех сообщений. Проект сделан на основе шаблона воркшопа Хекслет.

Стек
Python 3.12, FastAPI, uvicorn
PostgreSQL 16
uv — управление зависимостями
pydantic-settings — конфигурация через переменные окружения
Docker, Docker Compose
Что сделано в рамках задания

Исходная заготовка воркшопа запускалась только «у автора»: зависимости в requirements.txt без фиксации, пароль от базы прямо в main.py, не было Docker и Compose. Эндпоинты и SQL-запросы были в заготовке, задача — упаковка, конфигурация и запуск.

Что сделано:

зависимости переведены на uv (pyproject.toml, uv.lock), requirements.txt удалён, версия Python закреплена;
настройки собраны в config.py на pydantic-settings, в main.py больше нет зашитых адреса и пароля;
секреты вынесены в .env (он в .gitignore), в репозитории лежит .env.example;
добавлены .gitignore и .dockerignore (без .env, .git, .venv);
Dockerfile: зависимости ставятся до копирования кода, чтобы пересборка была быстрее;
compose.yaml: приложение и PostgreSQL поднимаются одной командой;
healthcheck с pg_isready проверяет, что база готова принимать подключения;
depends_on: condition: service_healthy — приложение стартует только после готовности базы;
volume pgdata — данные сохраняются после пересоздания контейнеров;
наружу проброшен только порт приложения, пароль подставляется через ${...}.

После выполнения задания отдельно нашла и исправила ошибку в compose.yaml (в объявление тома попала команда запуска) и повторила проверку.

Запуск

Нужен установленный и запущенный Docker (на macOS — Docker Desktop).

Склонировать репозиторий:
bash
   git clone https://github.com/mariqzm/guestbook-workshop.git
   cd guestbook-workshop
Создать .env по образцу и заполнить значения:
bash
   cp .env.example .env
Проверить конфигурацию (ничего не выводит, если всё в порядке):
bash
   docker compose config --quiet
Собрать и запустить:
bash
   docker compose up -d --build
Открыть документацию API: http://localhost:8000/docs

Остановить без удаления данных:

bash
docker compose down

Остановить и удалить данные базы (том pgdata):

bash
docker compose down -v
API
Метод	Путь	Описание
GET	/	Главная
GET	/health	Проверка, что сервис работает
GET	/messages	Список сообщений
POST	/messages	Добавить сообщение

Пример добавления сообщения:

bash
curl -X POST http://localhost:8000/messages \
  -H 'Content-Type: application/json' \
  -d '{"author": "Мария", "text": "Привет, гостевая книга!"}'
Проверено (30.10.2026)
docker compose config --quiet проходит без ошибок;
сервис поднимается командой docker compose up -d --build, база получает статус healthy, затем стартует приложение;
POST /messages создаёт сообщение (ответ 200), GET /messages возвращает его в списке;
после docker compose down и docker compose up -d сообщения сохраняются.