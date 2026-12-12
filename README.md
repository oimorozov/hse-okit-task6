# ОКиТ · Статический анализ и CI

[![Static analysis](https://github.com/oimorozov/hse-okit-task6/actions/workflows/static-analysis.yml/badge.svg)](https://github.com/oimorozov/hse-okit-task6/actions/workflows/static-analysis.yml)

Задание 6. Python-клиент обращается к Java-серверу для регистрации, входа, выхода и операций со счётом. В проекте 97 тестов, из них три используют настоящий сервер.

- [Аналитическая часть отчёта](ANALYSIS.md) объясняет исправления и настройки. В ней есть ссылки на [исходные журналы](reports/before).
- [Фактическая часть](reports/after/github-actions.md) — копия Markdown-артефакта [первого успешного запуска](https://github.com/oimorozov/hse-okit-task6/actions/runs/48994730660).
- [GitHub Actions](https://github.com/oimorozov/hse-okit-task6/actions/workflows/static-analysis.yml) публикует новый отчёт в **Summary** каждого запуска и в артефакте **static-analysis-report**. В архиве для сдачи последняя копия лежит в `reports/current/static-analysis.md`.

## Запуск

Нужны Python 3.12, Java 17 в `PATH` и Bash. Из корня проекта выполните команды в одном терминале.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
bash scripts/check.sh
```

Скрипт выполняет Black, Flake8, проверку сложности, Pyrefly, Vulture, Bandit и pytest. Результат сохраняется в `reports/current/static-analysis.md`. При первой ошибке скрипт возвращает ненулевой код. В [workflow](.github/workflows/static-analysis.yml) каждую стадию запускает отдельный шаг одного задания.

Для запуска только тестов достаточно `python -m pytest -q`. Фикстура сама выбирает свободный порт, запускает `server/HomeTask04Java.jar` и создаёт временную базу. Чтобы воспользоваться уже работающим учебным сервером, задайте `SERVER_URL`. Системные тесты регистрируют на нём временные учётные записи и меняют их баланс.

## Структура проекта

| Путь | Назначение |
| --- | --- |
| [src/ru/hse](src/ru/hse) | Модель счёта и формат ответов |
| [src/ru/hse/client](src/ru/hse/client) | Клиент, менеджер сессий и HTTP-запросы |
| [tests/ru/hse/client](tests/ru/hse/client) | Модульные, интеграционные и системные тесты |
| [server](server) | Исходный Java-сервер и его библиотеки |
| [scripts/check.sh](scripts/check.sh) | Команды проверок и сбор Markdown-отчёта |
| [GitHubURL.txt](GitHubURL.txt) | Ссылка на публичный репозиторий |
