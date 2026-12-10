# .scripts — автономные скрипты workflow

Папка игнорируется основным репозиторием и ведёт **свой git**. Каждый скрипт —
один этап пайплайна основного проекта, собранный вручную из его кода. Все
константы захардкожены внутри скрипта.

## Скрипты

| Файл | Этап | Код проекта |
|---|---|---|
| `01_create_game.py` | Создание игры в БД | `GameService` |
| `02_generate_bible.py` | Библия (объект `Bible`, собранный в коде) | `Bible` |
| `03_build_workspace.py` | Воркспейс рана: шаблон, `bible.json`, `trusted.json`, `opencode.json` | `WorkspaceBuilder`, `build_workspace_opencode_config` |
| `04_opencode_hello.py` | Запуск агента с промптом «hello world» | `SandboxAgentRunner` |
| `05_pipeline.py` | Пайплайн кода: юнит → глава → игра, финальные гейты | `GenerationPipeline` |
| `06_imagegen.py` | Изображения манифеста библии | `ImageGenerationFlow` |
| `07_validate.py` | Проверки воркспейса | `verify_trusted`, `WorkspaceChecks` |
| `08_run_report.py` | Отчёт запуска | `RunService.create_run` |
| `09_full_workflow.py` | Общий прогон 01–08 | — |

## Запуск

Из корня репозитория:

```powershell
backend\.venv\Scripts\python .scripts\09_full_workflow.py
backend\.venv\Scripts\python .scripts\03_build_workspace.py
```

Скрипты 05, 06 и 07 принимают путь рана (его печатает 03) аргументом; без
аргумента берётся последний собранный ран из `.scripts/runs/`.

## Что нужно снаружи

- 04 и 05 запускают агента через `SandboxAgentRunner`: бэкенд — env
  `SANDBOX_BACKEND` (`local` | `docker` | `k8s`), для `docker` ещё
  `SANDBOX_RUN_VOLUME`.
- 06 для настоящей генерации требует провайдера с `IMAGE` и `IMAGE_EDIT` и
  настоящий ключ; иначе пишет плейсхолдеры.
- 08 кладёт в `TokenVault` заглушку токена, если токена там нет.

## Правила

- Никаких моков, фейков, стабов — только код из `app/`.
- Никакого `input()` — все параметры захардкожены.
- Артефакты ранов (`.scripts/runs/`) не коммитируются.
