Практическая работа №5. Занятие 10. REST API задач CloudTasks

Учебный псевдоним: aibekmusabek3-del

Дата: 25.12.2026

Репозиторий: https://github.com/aibekmusabek3-del/cloudtasks-student01

Ветка: main

Версия приложения: 0.2.0

Исходный коммит: 8e8cd416cfbcf4a1e3b306003fdbbcf319ea6893

Среда: GitHub Codespaces, Python 3.12.11.

1. Цель работы

Реализовать REST API задач, проверить операции CRUD, фильтрацию, модели, ошибки и особенности временного хранения данных.

2. Запуск приложения

Команда запуска:

    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Локальный адрес: http://127.0.0.1:8000

Созданы app/schemas/__init__.py, app/schemas/task.py и app/api/tasks.py. Новый router подключён в app/main.py. Предыдущие router сохранены.

3. Таблица проверок

Основные операции CRUD выполнены в 10:26:40 UTC. Ошибочные запросы проверены в 10:27:16 UTC.

| № | Метод и адрес | Переданные данные | Код | Фактический ответ и объяснение |
|---|---|---|---|---|
| 1 | GET /tasks | Без параметров | 200 | []. В чистом процессе задач нет |
| 2 | POST /tasks | title: Study API, description: Complete practice 10, status: new, priority: normal | 201 | {"title":"Study API","description":"Complete practice 10","status":"new","priority":"normal","id":1}. Сервер назначил ID 1 |
| 3 | GET /tasks/1 | ID 1 в пути | 200 | {"title":"Study API","description":"Complete practice 10","status":"new","priority":"normal","id":1}. Созданная задача доступна |
| 4 | PUT /tasks/1 | title: Study API, description: Practice completed, status: done, priority: high | 200 | {"title":"Study API","description":"Practice completed","status":"done","priority":"high","id":1}. Поля заменены |
| 5 | GET /tasks/1 | ID 1 | 200 | {"title":"Study API","description":"Practice completed","status":"done","priority":"high","id":1}. Новое состояние подтверждено |
| 6 | GET /tasks?status=done | Query status | 200 | [{"title":"Study API","description":"Practice completed","status":"done","priority":"high","id":1}]. Фильтр возвращает подходящую задачу |
| 7 | DELETE /tasks/1 | ID 1 | 204 | Пустое тело. Задача удалена |
| 8 | GET /tasks/1 | ID удалённой задачи | 404 | {"detail":"Task not found"}. Запись отсутствует |
| 9 | POST /tasks | Название из пробелов или status: finished | 422 | Ошибки body.title и body.status. Некорректные записи не созданы |
| 10 | GET /tasks до и после перезапуска | Без параметров | 200 и 200 | До перезапуска присутствовала задача ID 2. После перезапуска получен [] |

После создания первой задачи GET /tasks также вернул массив с задачей ID 1.

4. Проверка моделей и ошибок

Входная модель TaskInput содержит title, description, status и priority. Выходная модель TaskOut дополнительно содержит положительный целочисленный id, который назначает сервер.

Название обязательно. Крайние пробелы удаляются. Разрешены статусы new, in_progress, done и приоритеты low, normal, high.

При POST с названием из пробелов получен код 422.

Фактический ответ:

    {"detail":[{"type":"string_too_short","loc":["body","title"],"msg":"String should have at least 1 character","input":"   ","ctx":{"min_length":1}}]}

При POST с неизвестным статусом finished получен код 422.

Фактический ответ:

    {"detail":[{"type":"literal_error","loc":["body","status"],"msg":"Input should be 'new', 'in_progress' or 'done'","input":"finished","ctx":{"expected":"'new', 'in_progress' or 'done'"}}]}

GET /tasks/abc вернул 422. Расположение ошибки path, task_id. Значение не является целым числом.

POST с клиентским id=99 вернул 422. Тип ошибки extra_forbidden, расположение body, id.

До и после ошибочных запросов GET /tasks вернул 200 и []. Ошибочные запросы не создали записи.

5. Самостоятельный сценарий

Первая собственная задача создана через POST /tasks в Swagger UI в 10:29:53 UTC. Получен код 201.

    {"title":"Prepare API contract","description":"Describe CloudTasks REST endpoints","status":"new","priority":"high","id":2}

Вторая задача создана в 10:31:04 UTC. Получен код 201.

    {"title":"Test task filtering","description":"Check task status filter","status":"new","priority":"normal","id":3}

GET /tasks в 10:31:05 UTC вернул обе задачи.

Задача 2 переведена в done полным PUT. Название, описание, приоритет и идентификатор сохранены.

GET /tasks?status=done вернул только задачу 2.

GET /tasks?status=new вернул только задачу 3.

DELETE /tasks/3 вернул 204 без тела. Последующий GET /tasks/3 вернул 404.

Задача 2 оставлена для проверки перезапуска.

6. Дополнительное задание

В 10:32:12 UTC выполнен PUT /tasks/2 только с названием Prepare API contract.

Получен код 200 и ответ:

    {"title":"Prepare API contract","description":"","status":"new","priority":"normal","id":2}

Следующий GET подтвердил такое же состояние.

Это показывает, что PUT выполняет полную замену. Пропущенные необязательные поля получают значения по умолчанию.

После эксперимента исходное описание, статус done и приоритет high восстановлены полным PUT.

7. Проверка перезапуска

До перезапуска в 10:32:34 UTC GET /tasks вернул код 200 и список:

    [{"title":"Prepare API contract","description":"Describe CloudTasks REST endpoints","status":"done","priority":"high","id":2}]

Сервер остановлен сочетанием Ctrl+C и запущен повторно.

После перезапуска в 10:33:06 UTC GET /tasks вернул 200 и [].

Старая задача ID 2 отсутствует. Дополнительная проверка в 10:35:21 UTC вернула 404 и {"detail":"Task not found"}.

В 10:34:34 UTC создана новая задача Verify API recovery. Получен код 201 и новый серверный ID 1.

    {"title":"Verify API recovery","description":"Check API after restart","status":"new","priority":"normal","id":1}

Последующее чтение новой задачи в 10:34:35 UTC вернуло код 200 и те же данные.

Хранилище представляет собой словарь в памяти процесса. После остановки процесса данные теряются. Сохранение кода в GitHub не сохраняет содержимое оперативной памяти.

8. OpenAPI и контракт

Описание API доступно через /openapi.json, интерактивная документация через /docs.

Зарегистрировано 14 операций на восьми путях, включая пять операций задач. В OpenAPI присутствуют схемы TaskInput и TaskOut.

OpenAPI описывает методы, адреса, параметры, модели и коды ответа. Документация сама по себе не подтверждает фактическое хранение данных.

Контракт сохранён в docs/api-tasks.md. README дополнен описанием API и примерами запросов.

9. Проверка прежних маршрутов

Исходная проверка выполнена в 10:25:34 UTC.
Повторная проверка выполнена в 10:34:35 UTC.

| Маршрут | До | После | Фактическое тело |
|---|---|---|---|
| / | 200 | 200 | {"service":"CloudTasks","version":"0.2.0"} |
| /health | 200 | 200 | {"status":"ok"} |
| /about | 200 | 200 | {"service":"CloudTasks","purpose":"Учебный сервис управления задачами","stage":"Первое серверное приложение"} |
| /info | 200 | 200 | {"project":"CloudTasks","author":"aibekmusabek3-del","lesson":4,"description":"Учебный сервис управления задачами"} |
| /lab/message | 200 | 200 | {"method":"GET","text":"hello"} |

Ответы предыдущих маршрутов не изменились.

Проверка зависимостей: No broken requirements found.

10. Подтверждения

docs-create-task.png содержит выполненный POST /tasks, собственное название, код 201 и ID 2.

restart-tasks.png содержит ответы GET /tasks до и после перезапуска с кодами 200 и фактическими телами.

11. Ответы на вопросы для защиты

Данные задач находятся в словаре процесса Python. Идентификатор назначается сервером с помощью счётчика.

Изменение через PUT подтверждается последующим GET. Удаление через DELETE подтверждается ответом 404 при повторном чтении.

TaskInput описывает входные поля. TaskOut дополнительно содержит серверный идентификатор.

После перезапуска задачи исчезают, поскольку постоянное хранилище пока не реализовано. Git сохраняет код и документы, а не содержимое памяти процесса.

12. Вывод

В ходе работы реализован REST API задач CloudTasks. Проверены все операции CRUD, фильтрация, валидация, ошибки и потеря данных после перезапуска.

Самостоятельный сценарий и дополнительное задание выполнены. После эксперимента приложение снова работает. Прежние маршруты сохранены.
