# Codex Game Studios — установка и использование

[Главная](../README.md) · [English](../EN/installation.md)

## Установка

```powershell
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

Откройте корень игры в Codex и сформулируйте желаемый результат обычными словами. Выберите `$design-game`, `$create-game`, `$improve-game` или `$playtest`; эти навыки независимы. Установка плагина не создаёт файлы в проекте.

Поддерживаются Web, Godot, Unity и Unreal. Навык читает структуру и команды самого проекта. Web helper требует Python 3.10+ и Bash (в Windows — Git for Windows); игровая сборка использует Node.js и зависимости из lockfile. Плагин не устанавливает редакторы и SDK, не добавляет hooks или настройки моделей. Если нужного инструмента нет, работа продолжается в доступных границах, а непроведённая сборка или игровая сессия помечается **NOT ASSESSED**.

Для ручного поиска ресурса из установленного пакета:

```text
python "<studio-package>/scripts/codex/studio.py" --project "<game-root>" path engines/web/create-game
```

[Контекст активного пакета](../resources/package-context.md)
