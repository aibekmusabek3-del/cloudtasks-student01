# CloudTasks начальный проект

Это готовый проверочный сервер занятия №2. Создание собственного сервера предусмотрено занятием №4. Запускать команды из корня проекта.

```bash
python -m pip install -r requirements-lock.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

В другом терминале: `curl http://127.0.0.1:8000/health`. Ожидается `{"status":"ok"}`. В Codespaces открыть порт 8000 через панель Ports; проверить `/`, `/health`, `/docs`. URL Codespaces не является постоянным production-развёртыванием.

Преподаватель: опубликовать этот каталог как шаблонный репозиторий, выполнить облачную приёмку из спецификации. Файл compose.lab.yml предназначен только для пробы PostgreSQL; переменная LAB_DB_PASSWORD должна быть задана до запуска. Не хранить пароль в репозитории.

## Текущая структура CloudTasks

- app/main.py создаёт приложение FastAPI и подключает router.
- app/api/__init__.py обозначает пакет Python.
- app/api/routes.py содержит четыре обработчика запросов.
- docs/architecture.md описывает архитектуру проекта.
- docs/architecture.png содержит схему компонентов.

Доступные маршруты: /, /health, /about, /info.

Запуск из корня проекта:

    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Документация API доступна по адресу /docs.

Правила работы с задачами и постоянное хранение данных планируются на следующих этапах.

## Исследование HTTP запросов

Модуль app/api/http_lab.py содержит учебные обработчики GET, POST, PUT и DELETE.

Запуск:

    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Примеры запросов:

    curl -i 'http://127.0.0.1:8000/lab/message?text=aibekmusabek3-del'
    curl -i -X POST http://127.0.0.1:8000/lab/message -H 'Content-Type: application/json' --data '{"text":"hello"}'

Учебные маршруты не сохраняют и не удаляют данные. Результаты проверок представлены в report-p04.md.

## REST API задач

Модели TaskInput и TaskOut находятся в app/schemas/task.py.
Маршруты задач находятся в app/api/tasks.py.

Поддерживаются GET, POST, PUT и DELETE. Доступна фильтрация по статусу.

Запуск:

    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Примеры:

    curl -i http://127.0.0.1:8000/tasks
    curl -i -X POST http://127.0.0.1:8000/tasks -H 'Content-Type: application/json' --data '{"title":"Study API"}'

Контракт API: docs/api-tasks.md
Отчёт: report-p05.md

Задачи хранятся только в памяти одного процесса. После перезапуска записи теряются. Прежние маршруты CloudTasks и /lab сохранены.

## Завершение второго модуля

HTTP лаборатория и REST API задач реализованы и проверены.

Данные задач пока хранятся в памяти процесса.

План завершения модуля: docs/module02-plan.md
Разбор контракта: docs/api-review.md
Отчёт по Git: report-p06.md

Следующий модуль предусматривает PostgreSQL и постоянное хранение задач.

## Структура PostgreSQL

Созданы таблицы users и tasks, первичные и внешние ключи, ограничения и учебные данные.

Модель: docs/data-model.md

SQL скрипты:

    db/01-schema.sql
    db/02-demo.sql
    db/03-checks.sql
    db/04-own-check.sql

Отчёт: report-p07.md

PostgreSQL использует постоянный том lab_db. API пока хранит задачи в памяти. Подключение базы к API предусмотрено занятием 16.

Пароль базы данных задаётся скрытым вводом и не хранится в репозитории.
