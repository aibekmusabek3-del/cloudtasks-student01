Практическая работа №7. Занятие 14. База данных CloudTasks

Учебный псевдоним: aibekmusabek3-del

Дата: 25.12.2026

Репозиторий: https://github.com/aibekmusabek3-del/cloudtasks-student01

Ветка: feature/module03-schema

Исходный коммит: 2bed92fcf3784567c267d0dc7175de4f370b1b0f

1. Цель работы

Спроектировать структуру PostgreSQL, создать связанные таблицы, проверить ограничения целостности и сохранность записей после перезапуска.

2. Исходное состояние и среда

CloudTasks версии 0.2.0 работает с FastAPI. REST API задач хранит записи в памяти процесса.

Среда: GitHub Codespaces, Linux, Python 3.12.11.

Docker: 29.10.2-3.
Docker Compose: 2.40.3.
PostgreSQL: 16.16.
Образ: postgres:16-bookworm.
Контейнер: cloudtasks-student01-db-1.
Том: cloudtasks-student01_lab_db.
База данных: cloudtasks.
Служебный пользователь PostgreSQL: cloudtasks.

До начала работы контейнеров и томов не было. Использован предоставленный compose.lab.yml.

Пароль введён скрытым способом и не сохранён в репозитории.

Команда запуска:

    docker compose -f compose.lab.yml up -d db

Контейнер достиг состояния healthy. pg_isready вернул accepting connections.

Служебный пользователь PostgreSQL предоставляет доступ к СУБД. Таблица users хранит профили будущего приложения. Эти профили пока не используются для аутентификации.

3. Модель данных

Таблица users

| Поле | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PRIMARY KEY, GENERATED ALWAYS AS IDENTITY |
| name | TEXT | NOT NULL, длина от 1 до 120 |
| email | TEXT | NOT NULL, UNIQUE, нижний регистр, проверка @ |
| role | TEXT | NOT NULL, user или admin, DEFAULT user |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Таблица tasks

| Поле | Тип | Ограничения |
|---|---|---|
| id | INTEGER | PRIMARY KEY, GENERATED ALWAYS AS IDENTITY |
| title | TEXT | NOT NULL, длина от 1 до 120, без крайних пробелов |
| description | TEXT | NOT NULL, до 2000 символов, DEFAULT пустая строка |
| status | TEXT | NOT NULL, new, in_progress, done, DEFAULT new |
| priority | TEXT | NOT NULL, low, normal, high, DEFAULT normal |
| due_date | DATE | Допускается NULL |
| owner_id | INTEGER | NOT NULL, FOREIGN KEY на users.id |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT CURRENT_TIMESTAMP |

Связь один ко многим. Один пользователь может иметь несколько задач. Каждая задача должна ссылаться на существующего владельца.

ON DELETE RESTRICT запрещает удаление пользователя, пока существуют связанные задачи.

Email уникален для определения профиля. Названия задач могут повторяться.

4. Создание схемы

Файл db/01-schema.sql выполнен в 11:11:17 UTC.

Фактический результат:

BEGIN
CREATE TABLE
CREATE TABLE
COMMIT

Подтверждены ограничения:

users_pkey PRIMARY KEY (id)
users_email_key UNIQUE (email)
tasks_pkey PRIMARY KEY (id)
tasks_owner_fk FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE RESTRICT

Проверены ограничения NOT NULL, CHECK и значения DEFAULT обеих таблиц.

5. Учебные данные и JOIN

Файл db/02-demo.sql выполнен в 11:13:18 UTC.

Фактический результат:

BEGIN
INSERT 0 1
INSERT 0 1
INSERT 0 1
COMMIT

Создан пользователь ID 1, Учебный пользователь, student01@example.invalid, роль user.

Выполнен запрос:

    SELECT t.id, t.title, t.status, t.priority, t.due_date,
           u.email AS owner
    FROM tasks AS t
    JOIN users AS u ON u.id = t.owner_id
    ORDER BY t.id;

Фактический результат:

| ID | Название | Статус | Приоритет | Дата выполнения | Владелец |
|---|---|---|---|---|---|
| 1 | Спроектировать базу CloudTasks | new | normal | NULL | student01@example.invalid |
| 2 | Проверить связь таблиц | in_progress | high | NULL | student01@example.invalid |

Обе задачи принадлежат пользователю ID 1. Email извлечён из таблицы users через JOIN и не дублируется в tasks.

6. Проверка ограничений целостности

Файл db/03-checks.sql выполнен в 11:14:00 UTC.

| Проверка | Некорректные данные | Ограничение | Результат |
|---|---|---|---|
| Повтор email | student01@example.invalid | users_email_key | PASS |
| Неизвестный владелец | owner_id=-1 | tasks_owner_fk | PASS |
| Неверный статус | finished | tasks_status_check | PASS |
| Пустое название | Строка из пробелов | tasks_title_check | PASS |
| Удаление владельца | DELETE пользователя ID 1 | tasks_owner_fk | PASS |

Каждый ожидаемый отказ перехвачен отдельно с проверкой имени ограничения.

Пробные изменения отменены. Получен ROLLBACK.

Количество пользователей после проверки: 1.
Количество задач после проверки: 2.

Ошибки PostgreSQL являются отказами СУБД, а не HTTP кодами. API в этих проверках не участвовал.

7. Самостоятельная проверка

Файл db/04-own-check.sql проверяет недопустимый приоритет urgent.

Фактический результат:

NOTICE: PASS: invalid priority urgent (tasks_priority_check)

Вставка отклонена ограничением CHECK. Транзакция отменена.

Запрос задач в работе:

    SELECT t.id, t.title, t.status, t.priority, u.email AS owner
    FROM tasks AS t
    JOIN users AS u ON u.id = t.owner_id
    WHERE t.status = 'in_progress'
    ORDER BY t.id;

Получена одна задача:

ID 2, Проверить связь таблиц, in_progress, high, student01@example.invalid.

В отличие от исходного JOIN с двумя строками результат содержит только задачу со статусом in_progress.

8. Перезапуск API

В 11:15:26 UTC в памяти API создана отдельная задача API memory restart check.

POST /tasks вернул 201 и ID 2. GET /tasks вернул список с этой задачей.

После перезапуска Uvicorn в 11:16:50 UTC GET /tasks вернул 200 и [].

GET /health вернул 200 и {"status":"ok"}.

Полное содержимое таблиц PostgreSQL до и после перезапуска API совпало.

Фактический результат сравнения:

PASS: SQL records unchanged after API restart

9. Перезапуск PostgreSQL

До перезапуска в 11:17:15 UTC существовали задачи ID 1 и 2 с владельцем student01@example.invalid.

Выполнена команда:

    docker compose -f compose.lab.yml restart db

После перезапуска в 11:17:17 UTC служба вернула accepting connections.

| Запись | До перезапуска | После перезапуска |
|---|---|---|
| Пользователь ID 1 | student01@example.invalid | student01@example.invalid |
| Задача ID 1 | Спроектировать базу CloudTasks, new, normal | Спроектировать базу CloudTasks, new, normal |
| Задача ID 2 | Проверить связь таблиц, in_progress, high | Проверить связь таблиц, in_progress, high |

Для сравнения всех полей использовано JSON представление обеих таблиц с упорядочиванием по id.

Контрольная сумма SHA256 до перезапуска API, после его перезапуска и после перезапуска PostgreSQL:

b27cb2caab1616b00932d053968cc20f5dfb10cbe8acaaeb04fd647558aa1a83

Дополнительно выполнено точное сравнение содержимого.

Фактический результат:

PASS: all SQL records unchanged after database restart

Том cloudtasks-student01_lab_db сохранён.

10. Границы реализации

API пока не подключён к PostgreSQL. Словарь API и таблицы PostgreSQL являются независимыми хранилищами.

Внешний ключ гарантирует существование владельца, но не определяет права пользователя на доступ к задаче.

Аутентификация и разграничение прав ещё не реализованы.

DEFAULT CURRENT_TIMESTAMP у updated_at назначает значение при создании записи. Для автоматического обновления времени при изменении строки необходим дополнительный механизм.

Отменённые пробные INSERT могут расходовать значения последовательности идентификаторов. Это не означает появление новых записей.

11. Подтверждения

db-schema.png содержит обе таблицы, первичные ключи, уникальный email и внешний ключ с RESTRICT.

db-checks.png содержит фактические сообщения пяти проверок, JOIN и сравнение записей до и после перезапуска PostgreSQL.

12. Вывод

Создана структура PostgreSQL с таблицами users и tasks. Подтверждены ключи, связь, ограничения, значения по умолчанию и сохранность учебных данных.

Все пять обязательных отказов и собственная проверка приоритета urgent выполнены успешно.

API восстановлен после перезапуска. Его временное хранилище пока не связано с PostgreSQL.
