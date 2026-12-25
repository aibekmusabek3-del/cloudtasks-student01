Практическая работа №4. Занятие 8. Исследование HTTP запросов CloudTasks

Учебный псевдоним: aibekmusabek3-del
Дата: 25.12.2026
Репозиторий: https://github.com/aibekmusabek3-del/cloudtasks-student01
Версия приложения: 0.2.0
Среда: GitHub Codespaces, Python 3.12.11
Ветка: main
Исходный коммит: c1af08a

1. Цель работы

Исследовать методы HTTP, параметры запроса, JSON, заголовки и обработку ошибок. Проверить восстановление доступа после остановки сервера.

2. Запуск приложения

Команда запуска:

    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

Локальный адрес: http://127.0.0.1:8000
Документация API: /docs
Видимость порта 8000: Private.

3. Изменения проекта

Создан файл app/api/http_lab.py. В app/main.py подключён новый router с префиксом /lab. Прежняя группа маршрутов сохранена. В OpenAPI зарегистрировано девять операций.

4. Таблица проверок

Проверки выполнены 25.12.2026 в 09:58:32 и 09:58:33 UTC. Адреса в таблице указаны относительно http://127.0.0.1:8000.

Все полученные HTTP ответы содержали Content-Type: application/json и Server: uvicorn. При запросах curl без явного Accept использовался Accept: */*.

| № | Метод | Адрес | Место передачи данных | Существенные заголовки | Код | Фактический ответ | Объяснение |
|---|---|---|---|---|---|---|---|
| 1 | GET | /lab/message | Без параметров | Accept: */* | 200 | {"method":"GET","text":"hello"} | Использовано значение по умолчанию |
| 2 | GET | /lab/message?text=aibekmusabek3-del | Query | Accept: */* | 200 | {"method":"GET","text":"aibekmusabek3-del"} | Возвращён переданный псевдоним |
| 3 | GET | /lab/messages/7 | Параметр пути | Accept: */* | 200 | {"method":"GET","message_id":7} | Идентификатор преобразован в целое число |
| 4 | POST | /lab/message | JSON, text: CloudTasks practice 4 | Content-Type: application/json, Accept: application/json | 200 | {"method":"POST","text":"CloudTasks practice 4","saved":false} | Текст принят, но не сохранён |
| 5 | PUT | /lab/message | JSON, text: updated | Content-Type: application/json | 200 | {"method":"PUT","text":"updated","saved":false} | Новое значение принято без сохранения |
| 6 | DELETE | /lab/message | Без тела | Accept: */* | 200 | {"method":"DELETE","deleted":false} | Фактическое удаление не выполняется |
| 7 | GET | /missing | Нет данных | Accept: */* | 404 | {"detail":"Not Found"} | Маршрут отсутствует |
| 8 | POST | /health | Без тела | Allow: GET в ответе | 405 | {"detail":"Method Not Allowed"} | Для данного маршрута разрешён GET |
| 9 | POST | /lab/message | Пустой JSON {} | Content-Type: application/json | 422 | {"detail":[{"type":"missing","loc":["body","text"],"msg":"Field required","input":{}}]} | В теле отсутствует обязательное поле text |
| 10 | GET | /health после остановки | Нет данных | HTTP ответ отсутствует | Нет | curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server | Соединение с остановленным сервером не установлено |

5. Дополнительные проверки

GET с кодированием пробела вернул 200 и {"method":"GET","text":"hello world"}.

GET /lab/messages/15 вернул 200 и {"method":"GET","message_id":15}.

GET /lab/messages/abc вернул 422.

Фактический ответ:

    {"detail":[{"type":"int_parsing","loc":["path","message_id"],"msg":"Input should be a valid integer, unable to parse string as an integer","input":"abc"}]}

Ошибка находится в параметре пути message_id. Значение abc нельзя преобразовать в целое число.

Дополнительное задание выполнено отправкой некорректного JSON без закрывающей фигурной скобки. Получен код 422.

Фактический ответ:

    {"detail":[{"type":"json_invalid","loc":["body",14],"msg":"JSON decode error","input":{},"ctx":{"error":"Expecting ',' delimiter"}}]}

При пустом объекте JSON синтаксически корректен, но отсутствует обязательное поле text. При некорректном JSON нарушен синтаксис самого документа.

6. Сравнение прежних маршрутов

Исходная проверка выполнена в 09:52:06 UTC.
Повторная проверка выполнена в 10:11:15 UTC.

| Маршрут | До | После | Тело ответа |
|---|---|---|---|
| / | 200 | 200 | {"service":"CloudTasks","version":"0.2.0"} |
| /health | 200 | 200 | {"status":"ok"} |
| /about | 200 | 200 | {"service":"CloudTasks","purpose":"Учебный сервис управления задачами","stage":"Первое серверное приложение"} |
| /info | 200 | 200 | {"project":"CloudTasks","author":"aibekmusabek3-del","lesson":4,"description":"Учебный сервис управления задачами"} |

Коды, значения и типы данных прежних маршрутов не изменились.

7. Остановка и восстановление сервера

Сервер остановлен сочетанием Ctrl+C.

В 10:10:30 UTC запрос к /health завершился ошибкой соединения. Код завершения curl равен 7. HTTP ответ не получен.

После повторного запуска в 10:11:15 UTC маршрут /health вернул 200 и {"status":"ok"}.

Маршруты /info и /lab/message также вернули 200.

Проверка зависимостей: No broken requirements found.

8. Параметры, заголовки и хранение

Query передаётся в адресе после знака вопроса. Параметр пути является частью адреса. Тело POST и PUT передаётся отдельно от адреса в формате JSON.

Content-Type: application/json сообщает формат передаваемого тела. Accept указывает предпочтительный формат ответа.

В учебных обработчиках POST, PUT и DELETE отсутствует код работы с хранилищем. Значения saved=false и deleted=false подтверждают отсутствие сохранения и удаления.

После PUT и DELETE повторный GET вернул исходный текст hello. База данных и конфигурация среды не изменялись.

9. Проверки через Swagger UI

POST /lab/message с текстом CloudTasks practice 4 вернул 200 и saved=false.

POST с пустым объектом {} вернул 422. Расположение ошибки: body, text.

PUT с текстом updated вернул 200 и saved=false.

DELETE вернул 200 и deleted=false.

Подтверждения для сдачи:
docs-post.png
validation-422.png

10. Ответы на вопросы для защиты

Операции с одним путём /lab/message различаются HTTP методом.

В GET данные передаются в query или пути. В POST данные передаются в теле запроса.

При HTTP ошибке сервер возвращает код и тело ответа. При остановленном сервере соединение не устанавливается.

PUT и DELETE не изменяют данные, поскольку учебные обработчики не работают с хранилищем.

11. Вывод

В ходе работы исследованы GET, POST, PUT и DELETE, параметры пути, query, JSON и заголовки.

Проверены ответы 200, 404, 405, 422 и отсутствие соединения. После повторного запуска работоспособность приложения восстановлена.

Предыдущие маршруты и документы проекта сохранены. Дополнительное задание выполнено.
