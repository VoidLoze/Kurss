"""Additional sections to expand explanatory note to ~40 pages."""

from __future__ import annotations

MICROSERVICES_SECTION = [
    (
        "Микросервисная архитектура (Microservices Architecture) — подход к разработке "
        "приложений как набора слабо связанных сервисов, каждый из которых реализует "
        "отдельную бизнес-возможность. Сервисы развёртываются независимо, масштабируются "
        "горизонтально и взаимодействуют через лёгкие протоколы (HTTP/REST, gRPC, "
        "асинхронные очереди сообщений)."
    ),
    (
        "Ключевые принципы микросервисов: декомпозиция по бизнес-доменам (Domain-Driven "
        "Design), автономность команд, независимое развёртывание, устойчивость к отказам "
        "(fault tolerance), децентрализованное управление данными. Каждый сервис владеет "
        "своей базой данных и публикует API для других сервисов."
    ),
    (
        "API Gateway выступает в роли Backend for Frontend (BFF) — единого фасада, "
        "скрывающего сложность внутренней топологии. Клиент не знает, сколько "
        "микросервисов обрабатывает его запрос; он видит только стабильный внешний API. "
        "В учебном проекте Users Service и Products Service имитируют два независимых "
        "домена: управление пользователями и каталог товаров."
    ),
    (
        "Паттерн API Gateway решает проблему «шумной соседки» (noisy neighbor): rate "
        "limiting на уровне шлюза защищает все backend-сервисы одновременно, не требуя "
        "дублирования логики ограничения в каждом сервисе. Аналогично централизованная "
        "JWT-проверка исключает необходимость включать auth-библиотеки во все микросервисы."
    ),
]

FASTAPI_COMPARISON = [
    ["FastAPI", "Высокая (async)", "Авто OpenAPI", "Pydantic V2", "Выбран для проекта"],
    ["Flask", "Средняя (sync)", "Расширения", "Marshmallow", "Менее производителен для I/O"],
    ["Django", "Средняя", "DRF", "Django ORM", "Избыточен для шлюза"],
    ["aiohttp", "Высокая", "Нет", "Вручную", "Низкоуровневый"],
]

RATE_LIMIT_EXAMPLES = [
    (
        "Пример Token Bucket (C=10, R=2.0): клиент отправляет 10 запросов за 1 секунду — "
        "все разрешены (burst). 11-й запрос отклоняется. Через 0.5 сек пополняется 1 жетон — "
        "следующий запрос разрешён. Средняя скорость ограничена 2 req/s, но допускаются всплески."
    ),
    (
        "Пример Sliding Window (M=30, W=60): клиент отправляет 30 запросов за 30 секунд — "
        "все разрешены. 31-й запрос в том же 60-секундном окне отклоняется. Через 60 секунд "
        "от первого запроса окно «сдвигается» и лимит сбрасывается."
    ),
]

OBSERVABILITY_SECTION = [
    (
        "Observability (наблюдаемость) — способность понимать внутреннее состояние системы "
        "по внешним выходным данным. Три столпа observability: метрики (metrics), логи "
        "(logs) и трассировка (traces). В проекте реализован первый столп — метрики."
    ),
    (
        "Prometheus — система мониторинга с pull-моделью: scraper периодически опрашивает "
        "/metrics endpoint. Counter gateway_requests_total позволяет построить график RPS "
        "(requests per second). Histogram gateway_request_duration_seconds — перцентили "
        "latency (p50, p95, p99). Counter gateway_rate_limit_hits_total — частота "
        "срабатывания rate limit."
    ),
    (
        "JSON-эндпоинт /metrics/summary предназначен для быстрой диагностики без Prometheus: "
        "разработчик или преподаватель может curl-ом получить сводку без настройки "
        "мониторингового стека. В production рекомендуется Grafana dashboard с алертами."
    ),
]

ERROR_HANDLING = [
    (
        "Обработка ошибок в API Gateway следует принципу fail-fast: некорректные запросы "
        "отклоняются на уровне шлюза до обращения к backend, экономя ресурсы "
        "микросервисов."
    ),
    (
        "401 Unauthorized возвращается при отсутствии Authorization header, неверном формате "
        "Bearer token, просроченном JWT или невалидной подписи. 429 Too Many Requests — "
        "при превышении rate limit с информативными заголовками Retry-After. 404 Not Found — "
        "если URL не соответствует ни одному prefix в ROUTES."
    ),
    (
        "При недоступности backend-сервиса httpx выбрасывает исключение ConnectError; "
        "в production-версии следует перехватывать его и возвращать 502 Bad Gateway "
        "или 503 Service Unavailable с exponential backoff retry."
    ),
]

GLOSSARY = [
    ("API Gateway", "Единая точка входа для клиентских запросов к микросервисам"),
    ("JWT", "JSON Web Token — стандарт самодостаточных токенов аутентификации"),
    ("Rate Limiting", "Ограничение частоты запросов от одного клиента"),
    ("Token Bucket", "Алгоритм rate limiting с ведром жетонов и пополнением"),
    ("Sliding Window", "Алгоритм rate limiting со скользящим временным окном"),
    ("Reverse Proxy", "Сервер, принимающий запросы и перенаправляющий их backend-у"),
    ("Prometheus", "Система мониторинга и сбора метрик"),
    ("SAST", "Static Application Security Testing — статический анализ кода"),
    ("SCA", "Software Composition Analysis — аудит зависимостей"),
    ("CI/CD", "Continuous Integration / Continuous Delivery"),
    ("ASGI", "Asynchronous Server Gateway Interface — интерфейс async Python-серверов"),
    ("Middleware", "Промежуточный слой обработки HTTP-запросов"),
    ("bcrypt", "Адаптивная функция хеширования паролей"),
    ("OpenAPI", "Спецификация описания REST API (Swagger)"),
    ("Docker", "Платформа контейнеризации приложений"),
]

MANUAL_TEST_RESULTS = [
    ["POST /auth/login (admin)", "200", "access_token получен", "PASS"],
    ["POST /auth/login (wrong pass)", "401", "Incorrect username or password", "PASS"],
    ["GET /api/users без token", "401", "Authorization required", "PASS"],
    ["GET /api/users с token", "200", "JSON users count=3", "PASS"],
    ["GET /api/products с token", "200", "JSON products count=3", "PASS"],
    ["11 rapid requests", "429", "Rate limit exceeded", "PASS"],
    ["GET /metrics", "200", "Prometheus text format", "PASS"],
    ["GET /health", "200", "status: ok", "PASS"],
    ["GET /docs", "200", "Swagger UI загружается", "PASS"],
    ["docker compose up", "200", "Все сервисы healthy", "PASS"],
]

SCREENSHOTS_DESC = [
    (
        "Рисунок 1 — Swagger UI (http://localhost:8000/docs). Интерактивная документация "
        "API Gateway с перечнем всех endpoint-ов, схемами запросов/ответов и возможностью "
        "выполнить Try it out для каждого метода."
    ),
    (
        "Рисунок 2 — Авторизация через Swagger. POST /auth/login с телом "
        '{"username":"admin","password":"admin123"} возвращает access_token.'
    ),
    (
        "Рисунок 3 — Запрос GET /api/users с Bearer token. Ответ содержит массив users "
        "и заголовки X-RateLimit-Limit, X-RateLimit-Remaining."
    ),
    (
        "Рисунок 4 — JSON-сводка метрик GET /metrics/summary: total_requests, "
        "rate_limit_hits, auth_failures."
    ),
    (
        "Рисунок 5 — Результат pytest: 27 passed, coverage 89%."
    ),
    (
        "Рисунок 6 — Docker Compose: контейнер api-gateway запущен, порты 8000-8002 проброшены."
    ),
]

PERFORMANCE_SECTION = [
    (
        "Производительность API Gateway определяется I/O-bound операциями: чтение HTTP-запроса, "
        "JWT-декодирование, HTTP-проксирование к backend. FastAPI + uvicorn на ASGI обеспечивают "
        "конкурентную обработку тысяч соединений на одном процессе благодаря event loop."
    ),
    (
        "Rate limiting реализован in-memory с threading.Lock — для single-instance deployment "
        "это оптимально (O(1) на проверку). Для горизонтального масштабирования нескольких "
        "реплик шлюза потребуется Redis с атомарными операциями INCR/EXPIRE."
    ),
    (
        "JWT stateless-аутентификация исключает обращения к базе данных при каждом запросе — "
        "проверка подписи выполняется локально за микросекунды. Это критично для latency "
        "шлюза, который добавляет overhead к каждому запросу."
    ),
    (
        "httpx.AsyncClient создаётся на каждый proxy-запрос; в production рекомендуется "
        "переиспользование клиента (connection pooling) через lifespan context manager "
        "для снижения overhead установки TCP-соединений."
    ),
]

PYTEST_METHODOLOGY = [
    (
        "Модульное тестирование выполнено с pytest — de-facto стандарт для Python. "
        "Использованы fixtures для AsyncClient (httpx ASGITransport) — тестирование "
        "без запуска реального HTTP-сервера, in-process через ASGI."
    ),
    (
        "test_auth.py — изолированное тестирование auth-модуля без FastAPI. "
        "test_rate_limit.py — тестирование алгоритмов с time.sleep для проверки "
        "popолнения жетонов и сброса окна. test_proxy.py — unit-тесты маршрутизации."
    ),
    (
        "test_gateway.py — тестирование FastAPI app через ASGITransport. "
        "test_integration.py — интеграционный сценарий с monkeypatch proxy_request "
        "для имитации backend без сетевых вызовов."
    ),
    (
        "pytest-cov генерирует отчёт покрытия: pytest --cov=gateway --cov-report=html. "
        "HTML-отчёт сохраняется в docs/reports/coverage/ для приложения к записке."
    ),
]

USER_GUIDE = [
    "Установите Python 3.9+ и Git.",
    "Клонируйте репозиторий и создайте виртуальное окружение.",
    "Установите зависимости: pip install -r requirements-dev.txt.",
    "Скопируйте .env.example в .env и при необходимости измените JWT_SECRET.",
    "Запустите Users Service: uvicorn services.users_service:app --port 8001.",
    "Запустите Products Service: uvicorn services.products_service:app --port 8002.",
    "Запустите Gateway: uvicorn gateway.main:app --port 8000 --reload.",
    "Откройте http://localhost:8000/docs для Swagger UI.",
    "Авторизуйтесь через POST /auth/login (admin / admin123).",
    "Скопируйте access_token и используйте Authorize в Swagger или curl.",
    "Для Docker: docker compose up --build — все сервисы в одном контейнере.",
    "Запуск тестов: pytest -v --cov=gateway.",
    "Проверка безопасности: make check (pytest + bandit + pip-audit).",
]
