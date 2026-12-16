<!-- README собирается из templates/readme/*.jinja командой just codegen. -->
# Учебная платформа

Итоговый проект курса «Язык Python для разработчиков». Администратор собирает курс из уроков и публикует его. Студент находит курс в каталоге, записывается, проходит уроки по порядку и видит свои оценки. Всё взаимодействие идёт через асинхронный REST API на FastAPI. Проверить путь от публикации до первой оценки можно в Swagger UI.

[Документация проекта](https://alexxios.github.io/python-course-project/) · [Справочник API](https://alexxios.github.io/python-course-project/platform/) · [Тестовые отчёты](https://alexxios.github.io/python-course-project/reports/)

## Services

| Service | Badges |
| --- | --- |
| [app](services/app/) | [![lint](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/services/app/badges/lint.json)](https://alexxios.github.io/python-course-project/reports/services/app/) [![tests](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/services/app/badges/tests.json)](https://alexxios.github.io/python-course-project/reports/services/app/) [![coverage](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/services/app/badges/coverage.json)](https://alexxios.github.io/python-course-project/reports/services/app/) |

## Libraries

| Library | Badges |
| --- | --- |
| [api_support](libs/api_support/) | [![lint](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/api_support/badges/lint.json)](https://alexxios.github.io/python-course-project/reports/libs/api_support/) [![tests](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/api_support/badges/tests.json)](https://alexxios.github.io/python-course-project/reports/libs/api_support/) [![coverage](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/api_support/badges/coverage.json)](https://alexxios.github.io/python-course-project/reports/libs/api_support/) |
| [db_support](libs/db_support/) | [![lint](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/db_support/badges/lint.json)](https://alexxios.github.io/python-course-project/reports/libs/db_support/) [![tests](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/db_support/badges/tests.json)](https://alexxios.github.io/python-course-project/reports/libs/db_support/) [![coverage](https://img.shields.io/endpoint?url=https%3A//alexxios.github.io/python-course-project/reports/libs/db_support/badges/coverage.json)](https://alexxios.github.io/python-course-project/reports/libs/db_support/) |

## Запуск через Docker Compose

Для запуска нужны Git и Docker с Compose. Команды ниже выполняются в терминале. Если репозиторий уже скачан, начните с его корневого каталога.

```bash
git clone https://github.com/Alexxios/python-course-project.git
cd python-course-project
test -f .env || cp .env.example .env
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml up --build -d --wait api
curl --fail http://127.0.0.1:8000/api/v1/health/ready
```

При первом запуске PostgreSQL создаёт локальную базу, контейнер `migrate` применяет миграции Alembic, затем запускается Uvicorn. Ответ `{"status":"ready"}` означает, что сервис принимает запросы и видит таблицу пользователей. Redis хранит счётчики запросов, Loki принимает журналы API. [Запуск в Compose](https://alexxios.github.io/python-course-project/quickstart/#docker-compose) · [Проверка готовности](https://alexxios.github.io/python-course-project/quickstart/#check-the-service)

Создайте администратора, чтобы наполнить пустой каталог. Команда запросит пароль длиной от 12 до 128 символов.

```bash
docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml exec api \
  uv run --no-sync python -m app create-admin --username admin --first-name Иван --last-name Петров
```

Для остановки выполните `docker compose --env-file .env -f infra/docker-compose.yml -f infra/docker-compose.dev.yml down`. Курсы, учётные записи и оценки сохраняются в томе PostgreSQL. Для разработки с SQLite команда `uv run --package app python -m app init-db` создаёт файл `learning.sqlite3` и применяет миграции. [Инструкция для локальной разработки](https://alexxios.github.io/python-course-project/quickstart/#local-development)

## От публикации курса до оценки

После запуска откройте Swagger UI. Все пути ниже указаны относительно `/api/v1`. [Локальный Swagger UI](http://127.0.0.1:8000/api/v1/docs)

1. Войдите администратором через `POST /auth/login` и вставьте полученный `access_token` в **Authorize**. Создайте черновик через `POST /admin/courses`, добавьте урок и вопрос с вариантами ответа. Опубликуйте курс через `PUT /admin/courses/{course_id}`, передав данные курса с `published: true`. [Методы администратора и формат вопроса](https://alexxios.github.io/python-course-project/platform/#administrator-api)
2. Зарегистрируйте студента через `POST /auth/register`, войдите под его именем и замените токен в **Authorize**. Найдите курс через `GET /courses` и запишитесь через `POST /courses/{course_id}/enroll`. После первой записи содержание курса фиксируется. [Регистрация и вход](https://alexxios.github.io/python-course-project/platform/#authentication) · [Видео публикации и записи на курс](https://alexxios.github.io/python-course-project/reports/services/app/playwright/tests-e2e-test-course-publication-py-test-draft-becomes-visible-and-enrollment-freezes-content-chromium/video.webm)
3. Откройте `GET /lessons/{lesson_id}` и отправьте ответы через `POST /lessons/{lesson_id}/attempts`. Сервер рассчитает балл. Когда студент наберёт проходной процент, откроется следующий урок. Урок без теста можно завершить через `POST /lessons/{lesson_id}/complete`. [Правила доступа и пример сдачи теста](https://alexxios.github.io/python-course-project/platform/#student-api-and-learning-rules)
4. Проверьте долю пройденных уроков в `GET /me/courses/{course_id}/progress` и оценки в `GET /me/attempts`. История сохраняет каждую принятую попытку, в том числе неудачную. Уже пройденные уроки доступны для повторения. [Сквозной тест независимости оценок двух студентов](services/app/tests/e2e/test_independent_students.py) · [Результаты в Allure](https://alexxios.github.io/python-course-project/reports/services/app/allure/)

Для повторения студент может запросить `POST /me/practice-quizzes`. По умолчанию сервис выбирает вопросы из пройденных уроков, начиная с тем, где средняя оценка ниже. Можно подключить генерацию новых вопросов через OpenAI, задав в `.env` переменные `QUIZ_GENERATOR=openai`, `OPENAI_MODEL` и `OPENAI_API_KEY`. Оценка за тренировку хранится отдельно от результата курса. [Тренировки и настройка генератора](https://alexxios.github.io/python-course-project/platform/#personalized-practice) · [Сквозной тест тренировки](services/app/tests/e2e/test_personalized_practice.py)

## Как устроен бэкенд

| Компонент | Реализация | Документация и отчёты |
| --- | --- | --- |
| Асинхронный API | [Маршруты FastAPI](services/app/src/app/routers/v1/) работают с БД через `AsyncSession`. Хеширование паролей вынесено в рабочие потоки. | [Асинхронные операции](https://alexxios.github.io/python-course-project/platform/#async-operations) |
| Валидация | [Схемы Pydantic](services/app/src/app/schemas.py) проверяют поля, а [правила обучения](services/app/src/app/learning.py) — порядок уроков и ответы. Если пропустить вопрос или выбрать несуществующий вариант, API вернёт 422 до записи попытки. | [Правила проверки ответов](https://alexxios.github.io/python-course-project/platform/#student-api-and-learning-rules) |
| Хранение данных | [Модели SQLAlchemy](services/app/src/app/models.py) и [миграции Alembic](services/app/src/app/migrations/versions/) задают схему PostgreSQL и SQLite. ORM передаёт пользовательские значения в SQL как параметры. | [Модель данных и миграции](https://alexxios.github.io/python-course-project/platform/#data-migrations-and-deployment) |
| Общие библиотеки | [api_support](libs/api_support/) отвечает за ошибки HTTP, проверку входных данных и лимиты запросов. [db_support](libs/db_support/) предоставляет асинхронные подключения, запуск миграций и постраничную выборку. | [Отчёт api_support](https://alexxios.github.io/python-course-project/reports/libs/api_support/) · [Отчёт db_support](https://alexxios.github.io/python-course-project/reports/libs/db_support/) |

Курс объединяет уроки, а урок — вопросы. Таблица `enrollments` связывает студентов с курсами. Завершения уроков и попытки сдачи теста привязаны к этой записи. Ограничения уникальности исключают повторную запись на курс и двойной зачёт урока. Порядок уроков задаётся внутри курса. Для вариантов ответов, ответов студента и снимка персонального теста модель использует JSON.

## Что сделано сверх базовых требований

- **Защита сессий и разграничение доступа.** Пароли хешируются Argon2id. При обновлении сессии меняются оба токена. Повторное предъявление использованного refresh-токена отзывает всю цепочку, включая последнюю выданную пару. Роль `readonly` даёт доступ к чтению своих учебных данных. [Аутентификация](https://alexxios.github.io/python-course-project/platform/#authentication) · [Матрица прав](https://alexxios.github.io/python-course-project/security/#access-policy)
- **Защита HTTP API.** Redis хранит общие для экземпляров сервиса лимиты запросов, nginx обеспечивает HTTPS. После каждого изменения в `main` и при ручном запуске на этой ветке CI выполняет Bandit, Semgrep, тесты HTTP/TLS и OWASP ZAP. В pull request статический анализ выполняется всегда, а запуск HTTP/TLS и ZAP зависит от изменённых файлов. [Лимиты запросов](https://alexxios.github.io/python-course-project/security/#request-defenses) · [Настройка HTTPS](https://alexxios.github.io/python-course-project/security/#https-with-nginx) · [Отчёты сканеров и проверок TLS](https://alexxios.github.io/python-course-project/reports/security/)
- **Мониторинг.** Prometheus собирает число запросов и время ответа по операциям API. В Grafana на одной панели видны HTTP-статусы, 95-й процентиль времени ответа и журналы из Loki. Чтобы открыть панель, выполните команду запуска Compose без имени сервиса `api`. [Конфигурация панели](infra/grafana/provisioning/boards/learning-api.json) · [Примеры запросов к метрикам и журналам](infra/README.md#local-monitoring) · [Локальная Grafana](http://localhost:3000/d/learning-api)
- **Генерация тестовых данных и браузерные проверки.** Hypothesis проверяет свойства расчёта баллов, Schemathesis генерирует запросы к каталогу по схеме OpenAPI. Playwright проходит публикацию и запись на курс в Chromium через Swagger UI и прикладывает видео к отчёту Allure. [Профили и запуск тестов](https://alexxios.github.io/python-course-project/platform/#tests) · [Видеозаписи в Allure](https://alexxios.github.io/python-course-project/ci-reports/#browser-videos)
- **Проверки в pull request.** По графу зависимостей Pants GitHub Actions определяет, какие пакеты затронуты изменением. Для них CI собирает тестовые отчёты и покрытие. В pull request публикуется сводка со ссылками на результаты конкретной ревизии. [Выбор пакетов](https://alexxios.github.io/python-course-project/ci-reports/#checks) · [Сводки для pull request](https://alexxios.github.io/python-course-project/ci-reports/#pull-request-summaries) · [Отчёт общих проверок](https://alexxios.github.io/python-course-project/reports/monorepo/)
- **Шаблоны сервисов и библиотек.** Команды `just new-service` и `just new-lib` создают Python-пакет с тестами и обновляют таблицы в README. Для сервиса есть примеры манифестов Kubernetes с проверками готовности и отдельной задачей миграции БД. [Инструменты разработки](https://alexxios.github.io/python-course-project/tools/#workspace-tooling) · [Манифесты сервиса](services/app/k8s/)

## Как запустить тесты

Для проверок нужны Python 3.14, `uv` и работающий Docker. Из корня репозитория выполните команды ниже. `just bootstrap` установит зависимости и Chromium.

```bash
uv tool install rust-just
just bootstrap
just test services/app
```

Pytest запускает модульные проверки и интеграционные тесты на временном PostgreSQL через Testcontainers. Четыре сквозных сценария поднимают отдельный стенд Compose и проверяют публикацию курса, пересдачу с сохранением результата, независимость прогресса двух студентов и тренировку по пройденному материалу. Запросы к OpenAI в тестах заменены ответами-заглушками. [Сквозные сценарии](services/app/tests/e2e/) · [Интеграционные тесты](services/app/tests/integration/)

Команда `just check` также проверяет общие библиотеки, инфраструктуру, стиль кода и сборку документации. Локальные результаты сервиса находятся в `reports/services/app/`. В опубликованном отчёте можно открыть результат каждого теста или посмотреть покрытие строк и ветвлений по модулям. [Allure](https://alexxios.github.io/python-course-project/reports/services/app/allure/) · [Покрытие кода](https://alexxios.github.io/python-course-project/reports/services/app/coverage/) · [Результаты Pytest в формате JUnit](https://alexxios.github.io/python-course-project/reports/services/app/junit.xml)
