# API Gateway — вариант 27

Курсовой проект по дисциплине «Методы и технологии программирования».

**Тема:** API-шлюз с rate limiting и аутентификацией  
**Язык:** Python (FastAPI)

## Описание

Высокопроизводительный API-шлюз, который:

- выполняет **JWT-аутентификацию** запросов;
- ограничивает частоту запросов (**token bucket** или **sliding window**);
- **маршрутизирует** запросы к backend-сервисам;
- собирает **метрики** (Prometheus + JSON summary).

## Документация проекта

| Документ | Путь |
|----------|------|
| Пояснительная записка | [docs/ПОЯСНИТЕЛЬНАЯ_ЗАПИСКА.md](docs/ПОЯСНИТЕЛЬНАЯ_ЗАПИСКА.md) |
| **Word-версия записки** | **[docs/ПОЯСНИТЕЛЬНАЯ_ЗАПИСКА.docx](docs/ПОЯСНИТЕЛЬНАЯ_ЗАПИСКА.docx)** |
| Задание на проект | [docs/ЗАДАНИЕ_НА_КУРСОВОЙ_ПРОЕКТ.md](docs/ЗАДАНИЕ_НА_КУРСОВОЙ_ПРОЕКТ.md) |
| Отчёт о тестировании | [docs/ОТЧЕТ_О_ТЕСТИРОВАНИИ.md](docs/ОТЧЕТ_О_ТЕСТИРОВАНИИ.md) |
| Отчёт по безопасности | [docs/ОТЧЕТ_БЕЗОПАСНОСТИ.md](docs/ОТЧЕТ_БЕЗОПАСНОСТИ.md) |
| Git Flow | [docs/GIT_FLOW.md](docs/GIT_FLOW.md) |
| Диаграммы | [docs/diagrams/](docs/diagrams/) |

## Архитектура

```
Клиент → API Gateway (8000) → Users Service (8001)
                             → Products Service (8002)
```

## Быстрый старт

### Локально

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

# Терминал 1
uvicorn services.users_service:app --port 8001

# Терминал 2
uvicorn services.products_service:app --port 8002

# Терминал 3
uvicorn gateway.main:app --port 8000 --reload
```

### Docker

```bash
docker compose up --build
```

## API

| Endpoint | Описание |
|----------|----------|
| `GET /` | Информация о шлюзе и маршрутах |
| `GET /health` | Health check |
| `POST /auth/login` | Получение JWT-токена |
| `GET /auth/me` | Текущий пользователь |
| `GET /api/users` | Прокси к Users Service |
| `GET /api/products` | Прокси к Products Service |
| `GET /metrics` | Метрики Prometheus |
| `GET /metrics/summary` | JSON-сводка метрик |

### Пример использования

```bash
# Авторизация
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Запрос через шлюз
curl http://localhost:8000/api/users \
  -H "Authorization: Bearer <TOKEN>"
```

**Тестовые пользователи:**

| Логин | Пароль | Роль |
|-------|--------|------|
| admin | admin123 | admin |
| user | user123 | user |

## Rate limiting

Стратегия задаётся переменной `RATE_LIMIT_STRATEGY`:

- `token_bucket` — алгоритм «ведро с жетонами» (по умолчанию);
- `sliding_window` — скользящее окно.

При превышении лимита возвращается `429 Too Many Requests` с заголовками `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `Retry-After`.

## Тестирование и безопасность

```bash
make check          # pytest + bandit + pip-audit
make test           # только тесты
make lint           # SAST (bandit)
make security       # SCA (pip-audit)
bash scripts/check.sh  # полная проверка + отчёты в docs/reports/
```

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`):
- pytest на Python 3.9, 3.11, 3.12
- bandit (SAST)
- pip-audit (SCA)

## Структура проекта

```
gateway/           # API-шлюз
services/          # Backend-сервисы (mock)
tests/             # Тесты pytest
docs/              # Пояснительная записка, отчёты, диаграммы
.github/workflows/ # CI/CD
```

## Swagger

- http://localhost:8000/docs
- http://localhost:8000/redoc
