"""Expanded content sections for 30-page explanatory note."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read_source(relative: str, max_lines: int | None = None) -> str:
    path = ROOT / relative
    lines = path.read_text(encoding="utf-8").splitlines()
    if max_lines:
        lines = lines[:max_lines]
    return "\n".join(lines)


INTRO_EXTRA = [
    (
        "Микросервисная архитектура стала доминирующим подходом при построении масштабируемых "
        "веб-систем. Компании Netflix, Amazon, Uber и другие перешли от монолитных приложений "
        "к набору независимо развёртываемых сервисов. Каждый микросервис имеет собственную "
        "базу данных, жизненный цикл и команду разработки. Однако для внешних клиентов "
        "обращение к десяткам различных endpoint-ов неприемлемо — требуется единый фасад."
    ),
    (
        "API-шлюз решает проблему фрагментации интерфейсов, предоставляя клиентам единый URL "
        "и унифицированный протокол взаимодействия. Помимо маршрутизации, шлюз берёт на себя "
        "сквозные (cross-cutting) задачи: аутентификацию, авторизацию, ограничение частоты "
        "запросов, кэширование, трансформацию протоколов, агрегацию ответов и мониторинг."
    ),
    (
        "Особую актуальность API-шлюзы приобрели в контексте обеспечения информационной "
        "безопасности. Централизованная проверка JWT-токенов позволяет единообразно "
        "контролировать доступ ко всем backend-сервисам. Rate limiting защищает систему от "
        "атак типа «отказ в обслуживании» (DoS) и предотвращает злоупотребление API."
    ),
    (
        "В рамках данного курсового проекта (вариант 27) реализован учебный, но функционально "
        "полный API-шлюз на языке Python с использованием фреймворка FastAPI. Проект "
        "демонстрирует полный цикл разработки: от анализа предметной области до "
        "контейнеризации, автоматизированного тестирования и настройки CI/CD-пайплайна."
    ),
]

ANALOG_DETAILS = [
    (
        "Kong Gateway",
        "Kong — один из наиболее популярных open-source API-шлюзов, построенный на "
        "NGINX и Lua. Поддерживает плагинную архитектуру. Kong Admin API позволяет "
        "управлять маршрутами программно. Недостаток для учебных целей — высокая "
        "сложность развёртывания и конфигурации.",
    ),
    (
        "Traefik",
        "Traefik — современный reverse proxy, написанный на Go. Автоматически обнаруживает "
        "сервисы в Docker и Kubernetes через labels. Поддерживает middleware для rate "
        "limiting и JWT. Оптимален для cloud-native окружений.",
    ),
    (
        "AWS API Gateway",
        "Managed-сервис Amazon Web Services с интеграцией Lambda, IAM-авторизацией и "
        "встроенным throttling. Преимущество — отсутствие необходимости администрировать "
        "инфраструктуру. Недостаток — vendor lock-in и стоимость при высоких нагрузках.",
    ),
    (
        "NGINX Plus",
        "Коммерческая версия NGINX с расширенными возможностями API Management, "
        "JWT-аутентификацией и rate limiting. Широко используется в enterprise-сегменте.",
    ),
]

JWT_SECTION = [
    (
        "JSON Web Token (JWT) — открытый стандарт (RFC 7519) для безопасной передачи "
        "утверждений (claims) между сторонами в виде JSON-объекта. Токен состоит из трёх "
        "частей, разделённых точками: Header.Payload.Signature."
    ),
    (
        "Header содержит тип токена (JWT) и алгоритм подписи (HS256, RS256). Payload "
        "содержит claims: sub (subject), exp (expiration), iat (issued at), role. "
        "Signature формируется HMAC-SHA256 от Header и Payload с секретным ключом."
    ),
    (
        "В проекте используется симметричный алгоритм HS256. Клиент получает токен через "
        "POST /auth/login и передаёт Authorization: Bearer <token> при каждом запросе."
    ),
]

RATE_LIMIT_MATH = [
    (
        "Математическая модель Token Bucket: пусть C — ёмкость ведра, R — скорость "
        "пополнения (жетонов/сек), T(t) — количество жетонов в момент t. При запросе: "
        "T(t) = min(C, T(t-1) + R·Δt) - 1. При отказе: retry_after = deficit / R."
    ),
    (
        "Математическая модель Sliding Window: пусть M — максимальное число запросов, "
        "W — размер окна в секундах. Остаются метки tᵢ > now - W. Запрос разрешён, "
        "если их количество меньше M."
    ),
    (
        "Token Bucket допускает burst до C запросов. Sliding Window обеспечивает жёсткий "
        "лимит M запросов за любой интервал W секунд без «пилы» Fixed Window."
    ),
]

REQUIREMENTS_FUNCTIONAL = [
    "Выдача JWT access token по логину и паролю (POST /auth/login).",
    "Проверка Bearer-токена для маршрутов /api/users и /api/products.",
    "Rate limiting с переключаемой стратегией (token_bucket / sliding_window).",
    "Возврат HTTP 429 с заголовками X-RateLimit-Limit, X-RateLimit-Remaining, Retry-After.",
    "Reverse proxy HTTP-запросов на Users Service (8001) и Products Service (8002).",
    "Экспорт метрик Prometheus на /metrics и JSON-сводки на /metrics/summary.",
    "Health check endpoint /health для мониторинга доступности.",
    "Автогенерация OpenAPI-документации (Swagger UI на /docs).",
]

REQUIREMENTS_NONFUNCTIONAL = [
    "Производительность: асинхронная обработка запросов (async/await, uvicorn).",
    "Масштабируемость: stateless JWT — шлюз не хранит сессии на сервере.",
    "Безопасность: bcrypt-хеширование паролей, SAST (bandit), SCA (pip-audit).",
    "Тестируемость: покрытие кода pytest ≥ 80%, модульная архитектура.",
    "Развёртываемость: Docker, docker-compose, переменные окружения.",
    "Наблюдаемость: метрики Prometheus, счётчики ошибок аутентификации.",
    "Сопровождаемость: Git Flow, CI/CD, README и пояснительная записка.",
]

TEST_CASES_DETAILED = [
    ("test_authenticate_valid_user", "Проверка успешной аутентификации admin/admin123"),
    ("test_authenticate_invalid_password", "Отклонение неверного пароля"),
    ("test_create_and_decode_token", "Корректность генерации и декодирования JWT"),
    ("test_expired_token", "Отклонение просроченного токена"),
    ("test_allows_requests_within_capacity", "Token bucket: 5 запросов при capacity=5"),
    ("test_rejects_when_empty", "Token bucket: 429 при исчерпании жетонов"),
    ("test_refills_over_time", "Token bucket: пополнение жетонов через 0.2 сек"),
    ("test_limits_requests_in_window", "Sliding window: лимит 3 запроса в окне"),
    ("test_protected_route_without_token", "GET /api/users без токена → 401"),
    ("test_protected_route_with_token", "GET /api/users с JWT → 200 + rate limit headers"),
]

MANUAL_TESTS = [
    "Запуск трёх сервисов локально (gateway:8000, users:8001, products:8002).",
    "POST /auth/login → получение access_token.",
    "GET /api/users с Bearer token → JSON со списком пользователей.",
    "GET /api/products с Bearer token → JSON с каталогом товаров.",
    "10+ последовательных запросов → получение HTTP 429.",
    "GET /metrics → текстовый вывод Prometheus-метрик.",
    "docker compose up --build → проверка контейнерного развёртывания.",
]

DOCKER_SECTION = [
    (
        "Контейнеризация реализована через Docker и Docker Compose. Dockerfile "
        "использует базовый образ python:3.12-slim, устанавливает зависимости из "
        "requirements.txt и копирует исходный код gateway/ и services/. Скрипт "
        "start.sh запускает три uvicorn-процесса."
    ),
    (
        "Файл docker-compose.yml описывает сервис api-gateway с пробросом портов "
        "8000-8002, переменными окружения и healthcheck-пробой на /health."
    ),
]

SECURITY_SECTION = [
    (
        "SAST-анализ выполняется bandit — проверка на hardcoded passwords, SQL injection, "
        "небезопасное использование pickle и subprocess. Результат: замечаний нет."
    ),
    (
        "SCA-анализ выполняется pip-audit — сверка версий с базой CVE. PyJWT обновлён "
        "до 2.12.0. Production Docker-образ собирается без dev/test-зависимостей."
    ),
    (
        "Рекомендации для production: JWT_SECRET в secrets manager, HTTPS, ограничение "
        "доступа к /metrics, PostgreSQL для пользователей."
    ),
]

DEV_STAGES = [
    ("1–2 нед.", "Выбор темы, анализ предметной области, постановка задачи", "Задание на проект"),
    ("3–4 нед.", "Проектирование архитектуры, диаграммы, выбор технологий", "Архитектурная схема"),
    ("5–7 нед.", "Реализация ядра: auth, rate limit, proxy, metrics", "Рабочий прототип"),
    ("8–9 нед.", "Backend-сервисы, middleware, Docker", "Полная функциональность"),
    ("10–11 нед.", "Тестирование, SAST/SCA, исправление дефектов", "Отчёты о тестах"),
    ("12 нед.", "Документирование, пояснительная записка", "Готовность к защите"),
]

DESIGN_PATTERNS = [
    (
        "Strategy (Стратегия)",
        "RateLimiter — абстрактный интерфейс, TokenBucketLimiter и SlidingWindowLimiter — "
        "конкретные стратегии. Позволяет переключать алгоритм rate limiting без изменения "
        "middleware через переменную окружения RATE_LIMIT_STRATEGY.",
    ),
    (
        "Middleware (Промежуточное ПО)",
        "HTTP-middleware FastAPI перехватывает все запросы и выполняет цепочку проверок "
        "до передачи управления endpoint-обработчикам или proxy.",
    ),
    (
        "Dependency Injection",
        "FastAPI Depends используется для get_current_user — декларативное внедрение "
        "зависимости аутентификации в endpoint /auth/me.",
    ),
    (
        "Reverse Proxy",
        "Паттерн прокси-сервера: gateway принимает запросы от имени backend-сервисов, "
        "скрывая их внутренние URL и порты от клиентов.",
    ),
]
