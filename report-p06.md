Практическая работа №6. Занятие 12. Git репозиторий CloudTasks

Учебный псевдоним: aibekmusabek3-del

Дата: 25.12.2026

Репозиторий: https://github.com/aibekmusabek3-del/cloudtasks-student01

Базовая ветвь: main

Тематическая ветвь: docs/module02-api

Дополнительная ветвь: docs/module02-checklist

Версия приложения: 0.2.0

1. Цель работы

Организовать историю разработки, создать независимые изменения в двух ветвях, выполнить слияние и проверить работоспособность проекта.

2. Исходное состояние

Рабочий каталог: /workspaces/cloudtasks-student01

Git 2.50.1.

Исходный коммит: 1f88c13154e6341f390a5851d60b4fab5860cce6

Предыдущая практическая работа опубликована. Локальная ветвь main совпадала с origin/main. Рабочая копия была чистой.

Автор Git настроен. Репозиторий и Codespace повторно не создавались.

3. Планирование и правила отслеживания

Создан docs/module02-plan.md. В документе определены изменение, порядок работы, распределение ролей разработчика и проверяющего, условия готовности.

При индивидуальной работе обе роли выполняет aibekmusabek3-del.

В .gitignore сохранены прежние правила и добавлены недостающие:

    venv/
    .pytest_cache/
    *.log
    .env.*
    !.env.example

Эти правила исключают виртуальное окружение, кэш, журналы и локальную конфигурацию. Образец .env.example без секретов может отслеживаться.

4. История коммитов

| Идентификатор | Ветвь | Сообщение | Назначение |
|---|---|---|---|
| 1f88c13 | main | Complete practical assignment P05 | Исходная версия API задач |
| da51250 | main | docs: record module 2 development plan | План и правила .gitignore |
| fad1a15 | docs/module02-api | docs: explain task API contract | Разбор контракта API |
| 4918382 | main | docs: record transition to persistent storage | Независимое уточнение плана |
| 7927adc | main | merge: complete module 2 API documentation | Слияние двух линий разработки |
| 4cb6415 | docs/module02-checklist | docs: add module 3 readiness checklist | Дополнительное задание |

Перед коммитами проверено содержимое индекса. Посторонние файлы не добавлялись.

5. Ветвление и слияние

От коммита da51250 создана тематическая ветвь docs/module02-api. В ней добавлен docs/api-review.md и создан коммит fad1a15.

После возвращения в main документ docs/api-review.md отсутствовал. Это подтвердило независимость изменений.

В main дополнен docs/module02-plan.md разделом о переходе к PostgreSQL. Создан коммит 4918382.

Слияние выполнено из main:

    git merge --no-ff docs/module02-api -m "merge: complete module 2 API documentation"

Git использовал стратегию ort. Конфликтов не возникло.

Фактический вывод проверки родителей:

    7927adc 4918382 fad1a15 merge: complete module 2 API documentation

Первый родитель относится к базовой ветви. Второй родитель относится к тематической ветви.

После слияния сохранены docs/module02-plan.md и docs/api-review.md.

Результат сравнения каталога app с коммитом 1f88c13 пустой. Python код не изменился.

6. Проверка приложения после слияния

Команда запуска:

    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Проверки выполнены 25.12.2026 в 10:45:37 UTC.

| Маршрут | Код | Фактический ответ |
|---|---|---|
| GET / | 200 | {"service":"CloudTasks","version":"0.2.0"} |
| GET /health | 200 | {"status":"ok"} |
| GET /about | 200 | {"service":"CloudTasks","purpose":"Учебный сервис управления задачами","stage":"Первое серверное приложение"} |
| GET /info | 200 | {"project":"CloudTasks","author":"aibekmusabek3-del","lesson":4,"description":"Учебный сервис управления задачами"} |
| GET /lab/message | 200 | {"method":"GET","text":"hello"} |
| GET /docs | 200 | Документация доступна |
| GET /openapi.json | Документ получен | 14 операций, из них 5 для задач |

Ответы прежних маршрутов соответствуют предыдущей версии приложения.

7. Проверка REST API задач

| Метод и адрес | Код | Фактический результат |
|---|---|---|
| GET /tasks | 200 | [] |
| POST /tasks | 201 | {"title":"Verify module 2","description":"","status":"new","priority":"normal","id":1} |
| GET /tasks/1 | 200 | {"title":"Verify module 2","description":"","status":"new","priority":"normal","id":1} |
| PUT /tasks/1 | 200 | {"title":"Verify module 2","description":"Merge checked","status":"done","priority":"normal","id":1} |
| GET /tasks/1 | 200 | {"title":"Verify module 2","description":"Merge checked","status":"done","priority":"normal","id":1} |
| GET /tasks?status=done | 200 | [{"title":"Verify module 2","description":"Merge checked","status":"done","priority":"normal","id":1}] |
| DELETE /tasks/1 | 204 | Пустое тело |
| GET /tasks/1 | 404 | {"detail":"Task not found"} |
| POST /tasks с status=finished | 422 | Ошибка literal_error, расположение body, status |

Фактический идентификатор созданной задачи равен 1.

PUT заменил поля существующей задачи. Фильтрация вернула завершённую задачу. После DELETE повторное чтение подтвердило отсутствие записи.

Собственный пример из docs/api-review.md проверен. Некорректный статус finished вызвал 422.

Проверка зависимостей: No broken requirements found.

8. Дополнительное задание

Создана отдельная ветвь docs/module02-checklist от merge-коммита 7927adc.

В docs/module02-checklist.md записаны пять условий готовности к модулю 3 и порядок проверки через Pull Request.

Изменения просмотрены через git diff --staged и сохранены коммитом 4cb6415.

Дополнительная ветвь оставлена отдельно от main.

9. Отправка на GitHub

Успешно отправлены ветви main, docs/module02-api и docs/module02-checklist.

После git fetch проверено соответствие ветвей удалённым ссылкам:

main и origin/main: 7927adc

docs/module02-api и origin/docs/module02-api: fad1a15

docs/module02-checklist и origin/docs/module02-checklist: 4cb6415

В origin/main подтверждено наличие docs/api-review.md, docs/module02-plan.md, docs/api-tasks.md и прежней архитектурной документации.

После публикации истории слияния рабочая копия была чистой.

Отчёт и обновление README сохраняются заключительным коммитом. Ссылка на него указывается в ответе задания после публикации.

10. Объяснение работы Git

Сохранение файла изменяет рабочую копию.

git add помещает выбранное содержимое в индекс.

git commit создаёт локальную запись истории.

git push передаёт коммиты в удалённую ветвь GitHub.

git diff --staged позволяет проверить содержимое будущего коммита.

.gitignore исключает ненужные неотслеживаемые файлы. Он не удаляет автоматически ранее отслеживаемые файлы и их историю.

Git сохраняет исходный код и документы, а не состояние запущенного процесса. Задачи CloudTasks находятся в оперативной памяти и исчезают после перезапуска. Для постоянного хранения на следующем этапе будет использоваться PostgreSQL.

11. Подтверждения

git-history.png показывает историю ветвей и двух родителей merge-коммита.

github-module02.png показывает базовую ветвь, финальный коммит и документы в собственном репозитории.

12. Вывод

Создан план разработки, выполнены независимые изменения в базовой и тематической ветвях. Слияние сохранило обе линии истории.

После слияния подтверждена работоспособность прежних маршрутов, документации и API задач. Дополнительное задание выполнено.
