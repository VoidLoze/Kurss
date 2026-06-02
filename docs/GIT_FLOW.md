# Git Flow — рабочий процесс

## Ветки

| Ветка | Назначение |
|-------|-----------|
| `main` | Стабильная версия, готовая к защите |
| `develop` | Интеграционная ветка разработки |
| `feature/*` | Новая функциональность |
| `fix/*` | Исправление ошибок |

## Conventional Commits

Формат сообщений коммитов:

```
<type>(<scope>): <описание>
```

Типы:
- `feat` — новая функциональность
- `fix` — исправление бага
- `docs` — документация
- `test` — тесты
- `ci` — CI/CD
- `refactor` — рефакторинг
- `chore` — прочие изменения

Примеры:
```
feat(auth): add JWT token validation
test(rate-limit): add sliding window tests
docs: add explanatory note
ci: add GitHub Actions pipeline
```

## Типичный workflow

```bash
git checkout develop
git checkout -b feature/my-feature
# ... изменения ...
git commit -m "feat(scope): description"
git checkout develop
git merge feature/my-feature
git checkout main
git merge develop
git push origin main
```

## CI/CD

При push в `main` или `develop` автоматически запускается GitHub Actions:
- pytest (Python 3.9, 3.11, 3.12)
- bandit (SAST)
- pip-audit (SCA)
