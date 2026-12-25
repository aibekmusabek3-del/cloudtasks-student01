# Практическая работа № 9. Вход и ролевой доступ CloudTasks

Учебный псевдоним: aibekmusabek3-del

Дата: 25.12.2026

Репозиторий: https://github.com/aibekmusabek3-del/cloudtasks-student01

Ветка: feature/module03-auth

## 1. Цель работы

Реализовать регистрацию, вход, аутентификацию по JWT и разграничение доступа к задачам CloudTasks. Проверить сохранность существующих данных.

## 2. Исходное состояние

Использована предыдущая версия CloudTasks 0.3.0 с PostgreSQL и миграцией 001_stage14.

До начала работы в базе находились один пользователь и три задачи с идентификаторами 1, 2 и 7. Владельцем всех задач являлся пользователь 1.

Python 3.12.11, pip 25.0.1, Git 2.50.1, PostgreSQL 16.16.

## 3. Миграция базы данных

Создана и применена миграция 002_auth с сохранением предыдущей миграции 001_stage14.

В таблицу users добавлено поле password_hash. Для существующего пользователя первоначально сохранено значение NULL.

Проверка Alembic не обнаружила расхождений между моделями и схемой базы.

Сравнение записей до и после миграции подтвердило сохранность пользователей, задач, идентификаторов и владельцев.

## 4. Регистрация пользователей

POST /auth/register создаёт пользователя с ролью user.

Зарегистрированы Student A с идентификатором 3 и Student B с идентификатором 4.

Успешная регистрация возвращает HTTP 201. Повторный email возвращает 409. Попытка передать роль admin, короткий пароль и пустое имя возвращают 422.

Ошибки проверки данных не раскрывают введённый пароль.

## 5. Хеширование паролей

Пароли обрабатываются с помощью pwdlib и Argon2id.

SQL проверка подтвердила наличие хешей Argon2id у зарегистрированных пользователей.

Два хеша одного пароля различаются благодаря случайной соли. Проверка обоих хешей с исходным паролем прошла успешно.

Пароли и их хеши не возвращаются в ответах API.

## 6. Вход и JWT

POST /auth/login проверяет учётные данные и выдаёт токен Bearer.

Используется алгоритм HS256. Срок действия токена составляет 30 минут.

Токен содержит sub, iat, exp, iss и aud.

Секрет подписи хранится вне репозитория.

Неверный пароль и неизвестный email возвращают одинаковую ошибку HTTP 401.

GET /auth/me определяет текущего пользователя по токену и возвращает его профиль без пароля и хеша.

## 7. Самостоятельные изменения приложения

Изменены app/api/tasks.py и app/services/tasks.py.

Все пять маршрутов задач требуют аутентификации.

Список задач фильтруется по текущему владельцу и указанному статусу.

При создании задачи владелец определяется сервером.

При чтении, изменении и удалении проверяются существование задачи и полномочия пользователя.

При изменении сохраняются id, owner_id и created_at. Поле updated_at обновляется.

## 8. Таблица доступа

| Операция | Без токена | Владелец | Другой пользователь | Администратор |
|---|---|---|---|---|
| GET /tasks | 401 | Свои задачи | Свои задачи | Все задачи |
| POST /tasks | 401 | 201 | 201 | 201 |
| GET /tasks/{id} | 401 | 200 | 403 | 200 |
| PUT /tasks/{id} | 401 | 200 | 403 | 200 |
| DELETE /tasks/{id} | 401 | 204 | 403 | 204 |
| GET /admin/users | 401 | 403 | 403 | 200 |

Таблица описывает правила доступа. Фактические испытания приведены в журнале ниже.

## 9. Проверка собственных задач

Пользователь A создал задачу 9, пользователь B создал задачу 10.

Каждый пользователь получил только собственные задачи. Фильтрация по статусу сохранила ограничение владельца.

Чтение и изменение собственной задачи вернули 200.

Удаление временной задачи 11 вернуло 204 с пустым телом. Повторное чтение вернуло 404.

Передача owner_id клиентом отклонена с кодом 422.

## 10. Проверка чужих задач

Пользователь B до назначения роли admin попытался прочитать, изменить и удалить задачу 9 пользователя A.

Все три операции вернули 403.

SQL сравнение подтвердило, что запрещённые изменение и удаление не изменили запись.

Внешний ключ проверяет существование владельца, но не полномочия пользователя. Поэтому необходима серверная проверка доступа.

## 11. Активация прежнего профиля

Выполнен локальный сценарий scripts.activate_demo.

Пользователь student01@example.invalid получил пароль без создания новой учётной записи.

Вход вернул 200. Идентификатор 1 сохранился.

Пользователь получил доступ к прежним задачам 1, 2 и 7.

## 12. Административный доступ

До назначения роли admin пользователь получил отказ при обращении к административному маршруту.

Через scripts.promote_admin пользователю B назначена роль admin.

Ранее выданный токен продолжил работать, поскольку актуальная роль определяется по записи в базе данных.

Администратор получил список пользователей и всех задач.

Чтение и изменение чужой временной задачи вернули 200. Владелец не изменился.

Удаление временной задачи 12 вернуло 204, повторное чтение вернуло 404.

## 13. Сохранность после перезапуска

Контрольная задача 9 прочитана до перезапуска API.

После перезапуска API прежний токен остался действительным.

После перезапуска PostgreSQL выполнен повторный вход и чтение задачи.

Полные JSON ответы во всех трёх случаях совпали.

Том PostgreSQL не удалялся.

## 14. Итоговое состояние базы

| ID пользователя | Email | Роль |
|---|---|---|
| 1 | student01@example.invalid | user |
| 3 | student.a@example.invalid | user |
| 4 | student.b@example.invalid | admin |

| ID задачи | Владелец | Статус |
|---|---|---|
| 1 | 1 | new |
| 2 | 1 | in_progress |
| 7 | 1 | in_progress |
| 9 | 3 | in_progress |
| 10 | 4 | new |

Итого три пользователя и пять задач.

Все исходные задачи сохранены без изменений.

## 15. Аутентификация и авторизация

Аутентификация определяет личность пользователя. Авторизация определяет разрешённые действия.

JWT подтверждает личность после проверки подписи и срока действия.

Роль и права доступа определяются сервером по актуальным данным PostgreSQL.

## 16. Значения HTTP кодов

200 означает успешное выполнение запроса.

201 означает создание ресурса.

204 означает успешное выполнение без тела ответа.

401 означает отсутствие действительной аутентификации.

403 означает недостаточные полномочия.

404 означает отсутствие ресурса.

409 означает конфликт данных.

422 означает ошибку проверки входных данных.

## 17. Границы реализации

Реализована учебная система аутентификации.

Подтверждение email, восстановление пароля, обновление токенов и серверный отзыв токенов не реализованы.

Удаление токена на стороне клиента не отзывает ранее выданный JWT.

Секреты и учётные данные не публикуются в GitHub.

## 18. Материалы работы

app/api/auth.py

app/api/admin.py

app/api/dependencies.py

app/api/tasks.py

app/api/validation_errors.py

app/core/security.py

app/services/tasks.py

app/schemas/auth.py

migrations/versions/002_auth.py

scripts/activate_demo.py

scripts/promote_admin.py

requirements-auth.txt

requirements-lock.txt

docs/api-tasks.md

docs/data-model.md

README.md

Скриншоты для сдачи: auth-roles.png и task-access.png.

## 19. Фактические журналы испытаний

Первоначальная регистрация обоих пользователей завершилась HTTP 201. Первое испытание остановилось из-за совпадения тестового пароля short с обозначением ошибки string_too_short. После замены тестового значения проверка отсутствия раскрытия пароля прошла успешно. Уже созданные пользователи сохранены.

```text
=== PRACTICE 09 / AUTHENTICATION ===
2026-12-25T12:18:41.078637+00:00
PASS: Alembic revision 002_auth
PASS: Initial database contains one user
PASS: Initial database contains three tasks
PASS: Legacy profile exists, password_hash is NULL
PASS: API started, health HTTP 200
PASS: GET /: HTTP 200, expected 200
PASS: API version 0.3.1
PASS: Anonymous access: HTTP 401, expected 401
PASS: Invalid token: HTTP 401, expected 401
PASS: Register A: HTTP 201, expected 201
PASS: Register B: HTTP 201, expected 201
PASS: User response contains no credentials
PASS: User response contains no credentials
PASS: Both registered roles are user
User A: id=3, role=user
User B: id=4, role=user
PASS: Duplicate email: HTTP 409, expected 409
PASS: Reject role=admin: HTTP 422, expected 422
PASS: Reject short password: HTTP 422, expected 422
FAIL: Validation response does not echo password
TEST STOPPED: RuntimeError
PASS: test API stopped
=== PRACTICE 09 / AUTHENTICATION ===
2026-12-25T12:19:37.081925+00:00
PASS: Alembic revision 002_auth
PASS: Resume: three existing users preserved
PASS: Initial database contains three tasks
PASS: Legacy profile exists, password_hash is NULL
PASS: API started, health HTTP 200
PASS: GET /: HTTP 200, expected 200
PASS: API version 0.3.1
PASS: Anonymous access: HTTP 401, expected 401
PASS: Invalid token: HTTP 401, expected 401
PASS: Existing user A preserved
PASS: Existing user B preserved
PASS: User response contains no credentials
PASS: User response contains no credentials
PASS: Both registered roles are user
User A: id=3, role=user
User B: id=4, role=user
PASS: Duplicate email: HTTP 409, expected 409
PASS: Reject role=admin: HTTP 422, expected 422
=== RECHECK PASSWORD VALIDATION ===
PASS: Reject short password: HTTP 422, expected 422
PASS: Validation response does not echo password
PASS: Reject empty name: HTTP 422, expected 422
PASS: Invalid registrations created no users
PASS: Wrong password: HTTP 401, expected 401
PASS: Unknown email: HTTP 401, expected 401
PASS: Same generic login error
PASS: Login A: HTTP 200, expected 200
PASS: Bearer token received, value hidden
PASS: Login B: HTTP 200, expected 200
PASS: Bearer token received, value hidden
PASS: Current profile A: HTTP 200, expected 200
PASS: Current profile B: HTTP 200, expected 200
PASS: User response contains no credentials
PASS: User response contains no credentials
PASS: Token identifies A
PASS: Token identifies B
SQL user=1 has_password=False argon2id=None
SQL user=3 has_password=True argon2id=True
SQL user=4 has_password=True argon2id=True
PASS: Both passwords stored as Argon2id hashes
PASS: Same password produces different salted hashes
=== TASK ACCESS ===
PASS: Create task A: HTTP 201, expected 201
PASS: Create task B: HTTP 201, expected 201
PASS: Server assigns current user as owner
Task A: id=9, owner_id=3
Task B: id=10, owner_id=4
PASS: Reject client owner_id: HTTP 422, expected 422
PASS: GET /tasks: HTTP 200, expected 200
PASS: User 3 sees only own tasks
PASS: GET /tasks?status=new: HTTP 200, expected 200
PASS: Status filter preserves owner restriction
PASS: GET /tasks: HTTP 200, expected 200
PASS: User 4 sees only own tasks
PASS: GET /tasks?status=new: HTTP 200, expected 200
PASS: Status filter preserves owner restriction
PASS: Read own task: HTTP 200, expected 200
PASS: Update own task: HTTP 200, expected 200
PASS: PUT preserved owner_id
PASS: PUT preserved task ID
PASS: PUT preserved created_at
PASS: Foreign GET: HTTP 403, expected 403
PASS: Foreign PUT: HTTP 403, expected 403
PASS: Foreign PUT changed no data
PASS: GET /tasks/9: HTTP 200, expected 200
SQL BEFORE FOREIGN DELETE: [{"id": 9, "title": "P09 control task A", "description": "Persistence test", "status": "in_progress", "priority": "normal", "due_date": null, "owner_id": 3, "created_at": "2026-12-25 12:19:40.619582+00:00", "updated_at": "2026-12-25 12:19:40.699452+00:00"}]
PASS: Foreign DELETE: HTTP 403, expected 403
SQL AFTER FOREIGN DELETE: [{"id": 9, "title": "P09 control task A", "description": "Persistence test", "status": "in_progress", "priority": "normal", "due_date": null, "owner_id": 3, "created_at": "2026-12-25 12:19:40.619582+00:00", "updated_at": "2026-12-25 12:19:40.699452+00:00"}]
PASS: Foreign DELETE changed no data
PASS: GET /tasks/9: HTTP 200, expected 200
PASS: User denied admin endpoint: HTTP 403, expected 403
PASS: Missing task: HTTP 404, expected 404
PASS: Invalid task ID: HTTP 422, expected 422
PASS: POST /tasks: HTTP 201, expected 201
PASS: Delete own task: HTTP 204, expected 204
PASS: DELETE 204 has empty body
PASS: GET /tasks/11: HTTP 404, expected 404
=== LEGACY PROFILE ===
PASS: Local script scripts.activate_demo completed
PASS: Legacy login: HTTP 200, expected 200
PASS: Bearer token received, value hidden
PASS: GET /auth/me: HTTP 200, expected 200
PASS: Legacy profile ID preserved
PASS: GET /tasks: HTTP 200, expected 200
PASS: Legacy user can access original tasks 1, 2, 7
=== ADMINISTRATOR ===
PASS: Local script scripts.promote_admin completed
PASS: GET /auth/me: HTTP 200, expected 200
PASS: Existing token uses updated database role
PASS: Admin user list: HTTP 200, expected 200
PASS: User response contains no credentials
User 1: role=user
PASS: User response contains no credentials
User 3: role=user
PASS: User response contains no credentials
User 4: role=admin
PASS: Admin task list: HTTP 200, expected 200
PASS: Admin sees tasks of all owners
PASS: POST /tasks: HTTP 201, expected 201
PASS: Admin foreign GET: HTTP 200, expected 200
PASS: Admin foreign PUT: HTTP 200, expected 200
PASS: PUT preserved owner_id
PASS: PUT preserved task ID
PASS: Admin foreign DELETE: HTTP 204, expected 204
PASS: GET /tasks/12: HTTP 404, expected 404
=== PERSISTENCE ===
PASS: GET /tasks/9: HTTP 200, expected 200
BEFORE RESTART: {"title": "P09 control task A", "description": "Persistence test", "status": "in_progress", "priority": "normal", "due_date": null, "id": 9, "owner_id": 3, "created_at": "2026-12-25T12:19:40.619582Z", "updated_at": "2026-12-25T12:19:40.699452Z"}
PASS: test API stopped
PASS: API started, health HTTP 200
PASS: Old token after API restart: HTTP 200, expected 200
PASS: Complete task response preserved after API restart
AFTER API RESTART: {"title": "P09 control task A", "description": "Persistence test", "status": "in_progress", "priority": "normal", "due_date": null, "id": 9, "owner_id": 3, "created_at": "2026-12-25T12:19:40.619582Z", "updated_at": "2026-12-25T12:19:40.699452Z"}
PASS: PostgreSQL restarted and ready
PASS: Login after DB restart: HTTP 200, expected 200
PASS: Bearer token received, value hidden
PASS: GET /tasks/9: HTTP 200, expected 200
PASS: Complete task response preserved after DB restart
AFTER DB RESTART: {"title": "P09 control task A", "description": "Persistence test", "status": "in_progress", "priority": "normal", "due_date": null, "id": 9, "owner_id": 3, "created_at": "2026-12-25T12:19:40.619582Z", "updated_at": "2026-12-25T12:19:40.699452Z"}
PASS: All three original task records unchanged
PASS: Legacy user unchanged except password activation
=== FINAL DATABASE ===
{"id": 1, "email": "student01@example.invalid", "role": "user", "has_password": true}
{"id": 3, "email": "student.a@example.invalid", "role": "user", "has_password": true}
{"id": 4, "email": "student.b@example.invalid", "role": "admin", "has_password": true}
{"id": 1, "title": "Спроектировать базу CloudTasks", "owner_id": 1, "status": "new"}
{"id": 2, "title": "Проверить связь таблиц", "owner_id": 1, "status": "in_progress"}
{"id": 7, "title": "Подключить PostgreSQL", "owner_id": 1, "status": "in_progress"}
{"id": 9, "title": "P09 control task A", "owner_id": 3, "status": "in_progress"}
{"id": 10, "title": "P09 task B", "owner_id": 4, "status": "new"}
Users: 3
Tasks: 5
=== ALL P09 TESTS PASSED ===
```

## 20. Вывод

Реализована аутентификация и проверка прав доступа CloudTasks 0.3.1.

Регистрация, вход, хеширование паролей, JWT, разграничение доступа и административные операции проверены.

Исходные записи сохранены после миграции и перезапусков.

Заключительные проверки Alembic и pip check прошли успешно. Маршрут /health вернул status ok.

Все основные технические испытания завершены успешно.
