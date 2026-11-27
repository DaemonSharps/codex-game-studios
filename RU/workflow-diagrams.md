# Схемы работы со студией

[Главная](../README.md) · [English](../EN/workflow-diagrams.md)

Схемы показывают порядок действий и точки, где нужно принять решение. Начальный сценарий зависит от того, создаёте ли вы новую игру или продолжаете существующую. [Сценарии работы](workflows.md)

## Прототип в режиме `minimal`

```mermaid
flowchart TD
    A["$prototype<br/>Идея игры"] --> B["Согласовать описание<br/>design/game-brief.md"]
    B --> C["Играбельный прототип<br/>prototypes/name/"]
    C --> D["Поиграть и выбрать правку"]
    D -->|Нужна ещё правка| C
    D -->|Готов к развитию| E["Развить прототип в веб-проект"]
    E --> F["Добавить функцию и проверить игровой сценарий"]
    F -->|Следующая функция| F
    F -->|Подготовка к выпуску| G["$cut и $release-checklist"]
```

## Этапы в режимах `standard` и `full`

```mermaid
flowchart TD
    A["Концепция<br/>$brainstorm, $setup-engine, $map-systems"]
    A --> B["Проектирование систем<br/>$design-system, $design-review"]
    B --> C["Техническая подготовка<br/>$create-architecture, $test-setup"]
    C --> D["Предпроизводство<br/>$ux-design, $vertical-slice, $create-stories"]
    D --> E["Разработка<br/>$sprint-plan, $dev-story, $story-done"]
    E --> F["Доработка<br/>$perf-profile, $balance-check, $team-qa"]
    F --> G["Выпуск<br/>$release-checklist, $launch-checklist, $team-release"]
```

`$next-step` помогает определить этап. `$gate-check` проверяет готовность там, где этого требует режим проекта.

## Дизайн системы и интерфейса

```mermaid
flowchart LR
    A["$map-systems<br/>Выбрать систему"] --> B["$design-system<br/>Правила и критерии приёмки"]
    B --> C["$design-review<br/>Сверить с концепцией игры"]
    C --> D["$ux-design<br/>Спроектировать затронутые экраны"]
    D --> E["$ux-review<br/>Проверить сценарии взаимодействия"]
```

Утверждённая спецификация интерфейса служит входом для `$team-ui`. Для проверки связи между несколькими системами используйте `$review-all-gdds`.

## Реализация задачи и проверки

```mermaid
flowchart TD
    A["$story-readiness<br/>Уточнить границы и критерии задачи"] --> B["$qa-plan<br/>Определить проверки"]
    B --> C["$dev-story<br/>Реализовать согласованную задачу"]
    C --> D["$smoke-check и проверки из плана"]
    D -->|Есть замечания| C
    D -->|Подтверждены критерии| E["$story-done<br/>Зафиксировать результат"]
```

`$test-evidence-review` проверяет качество подтверждений, а `$regression-suite` помогает найти пробелы в регрессии. Наблюдения по реальному плейтесту можно собрать через `$playtest-report`.

## Подключение существующей игры

```mermaid
flowchart LR
    A["$start или $adopt"] --> B["Определить движок, состояние кода и документов"]
    B --> C["Согласовать область подключения"]
    C --> D["$next-step<br/>Выбрать работу для текущего этапа"]
```

[Исходные схемы для Claude Code](../docs/skill-flow-diagrams.md)
