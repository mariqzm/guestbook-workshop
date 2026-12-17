# Changelog

## [1.1.0] - 2026-12-17

### Changed
- Обновлено приветственное сообщение API.
- Усилена проверка приветствия в автоматических тестах.

### Added
- Конфигурация развёртывания версионных образов из GHCR.
- Поддержка обновления и rollback через APP_VERSION.

### Compatibility
- Схема PostgreSQL не изменена.
- Сохранена обратная совместимость с v1.0.0.

## [1.0.0] - 2026-12-17

### Added
- Guestbook API на FastAPI.
- Хранение сообщений в PostgreSQL.
- Dockerfile и Docker Compose.
- Управление зависимостями через uv.
- Конфигурация через pydantic-settings.
- Healthcheck и постоянный volume PostgreSQL.
- Автоматические проверки Ruff и pytest.
- CI/CD на GitHub Actions.
- Публикация Docker-образов в GHCR.
- Поддержка архитектур AMD64 и ARM64.
- Поддержка версионных тегов SemVer.
