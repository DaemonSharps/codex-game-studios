# Codex Game Studios

[English](EN/README.md)

Codex Game Studios — адаптация Claude Code Game Studios для разработки игр в Codex. В комплекте 75 скиллов студии, три алиаса, скилл настройки проекта и 49 ролей субагентов. Студия охватывает путь от идеи и браузерного прототипа до разработки, плейтестов и выпуска. [Исходный репозиторий Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios)

<a id="install-from-github"></a>
<a id="установка-из-github--install-from-github"></a>

## Установка из GitHub

Эти команды добавляют маркетплейс и устанавливают плагин в профиль Codex. Их достаточно выполнить один раз в терминале.

```powershell
codex plugin marketplace add DaemonSharps/codex-game-studios
codex plugin add codex-game-studios@codex-game-studios
```

Откройте корневую папку игры в Codex и вызовите `$game-studios-setup`. После просмотра списка файлов попросите применить настройку. Затем откройте новый чат в этой папке и вызовите `$next-step`. [Установка, настройка игры и обновление](RU/installation.md)

<a id="use-a-local-clone-as-a-template"></a>

## Локальный шаблон

Клон репозитория можно открыть в Codex как отдельный шаблон игры. [Запуск из локального клона](RU/installation.md#локальный-клон-как-шаблон-проекта)

## Первый запуск

- `$prototype` начинает работу над браузерным прототипом по вашей идее.
- `$start` помогает настроить движок или подключить к студии существующую игру.
- `$next-step` показывает текущий этап проекта и предлагает следующий шаг.

<a id="configuration"></a>

## Настройки проекта

`project.yaml` хранит настройки проекта, а `project.local.yaml` — личные переопределения. [Настройки и скрипты](RU/workflows.md#настройки-проекта-и-скрипты)

## Документация

- [Установка и обновление](RU/installation.md)
- [Сценарии работы со студией](RU/workflows.md)
- [Схемы сценариев](RU/workflow-diagrams.md)
- [Правила студии по задачам](RU/studio-rules.md)
- [Хуки Codex](RU/hooks.md)

## Лицензия

Исходный шаблон и его адаптация распространяются по лицензии MIT. [Текст лицензии](LICENSE)
