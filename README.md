# CloudTasks

Для версии 0.3.0 перед запуском API необходимо выполнить настройку соединения и PostgreSQL из раздела «Постоянное хранение задач» ниже.

Для версии 0.3.0 перед запуском API необходимо выполнить настройку соединения и PostgreSQL из раздела «Постоянное хранение задач» ниже.

Проект начат с проверочного сервера занятия №2. Текущая версия 0.3.0 использует PostgreSQL. Создание собственного сервера предусмотрено занятием №4. Запускать команды из корня проекта.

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

На ранних этапах правила работы с задачами и постоянное хранение только планировались.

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

На занятиях 9 и 10 задачи хранились в памяти процесса. В версии 0.3.0 используется PostgreSQL. Прежние маршруты CloudTasks и /lab сохранены.

## Завершение второго модуля

HTTP лаборатория и REST API задач реализованы и проверены.

На момент завершения второго модуля данные задач хранились в памяти процесса.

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

PostgreSQL использует постоянный том lab_db. На занятии 14 API ещё хранил задачи в памяти. Подключение PostgreSQL выполнено на занятии 16.

Пароль базы данных задаётся скрытым вводом и не хранится в репозитории.

## Постоянное хранение задач

Текущая версия CloudTasks 0.3.0 использует FastAPI, SQLAlchemy 2, Psycopg 3, PostgreSQL 16 и Alembic.

Установка зависимостей:

    python -m pip install -r requirements-lock.txt

Подготовка параметров соединения в терминале:

    read -r -s -p 'Пароль учебной БД: ' LAB_DB_PASSWORD
    echo
    export LAB_DB_PASSWORD
    export DB_HOST=127.0.0.1
    export DB_PORT=5432
    export DB_USER=cloudtasks
    export DB_NAME=cloudtasks

Запуск PostgreSQL:

    docker compose -f compose.lab.yml up -d db
    docker compose -f compose.lab.yml exec -T db pg_isready -U cloudtasks -d cloudtasks

Для существующей схемы занятия 14 сначала выполнить:

    python -m scripts.verify_stage14
    python -m alembic current

Только при успешной сверке и отсутствии зарегистрированной версии:

    python -m alembic stamp 001_stage14

Для новой пустой БД применяется upgrade head без stamp.

Проверка миграций и подготовка профиля:

    python -m alembic upgrade head
    python -m alembic current
    python -m alembic check
    python -m scripts.prepare_demo
    python -m scripts.db_check

Запуск API в терминале с параметрами подключения:

    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Для текущей базы используется постоянный том lab_db. Не удалять том при перезапуске.

Baseline: 001_stage14.

ORM-модели находятся в app/models. Соединение и Session определены в app/db. Операции CRUD находятся в app/services/tasks.py.

Контракт прежних маршрутов сохранён. Добавлен срок due_date и серверные поля owner_id, created_at и updated_at.

PUT полностью заменяет пользовательские поля, сохраняя владельца, идентификатор и время создания.

Аутентификация и проверка прав доступа пока не реализованы. Учебный порт должен оставаться Private.

Результаты проверок представлены в report-p08.md.

## CloudTasks 0.3.1

Практическая работа № 9.

Добавлены регистрация, вход по JWT и ролевой доступ.

Перед запуском необходимо задать LAB_DB_PASSWORD и постоянный случайный AUTH_SECRET длиной не менее 32 байт.

Установка зависимостей:

```bash
python -m pip install -r requirements-lock.txt
python -m alembic upgrade head
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Старый профиль активируется командой `python -m scripts.activate_demo`.

Роль администратора назначается локально командой `python -m scripts.promote_admin`.

Отчёт: [report-p09.md](report-p09.md).
