---
name: app-intelligence
description: Анализ рынка iOS / Google Play приложений через публичный Appfigures Explorer API (`/exs`, `/exsc`). Используй этот скилл, когда пользователь хочет узнать revenue/downloads приложения, сравнить издателей, найти топ-релизы за период, исследовать нишу или жанр, посмотреть портфель разработчика, MoM-динамику или географию выручки. Триггеры включают: упоминание App Store / Google Play research, "сколько зарабатывает app", "топ приложений в категории X", "нашёл я разработчика Y, что у него лучшее", "как ниша Z себя чувствует", "найди приложения по ключевику", "ASO research", "App Intelligence", "Appfigures", "downloads estimate", "revenue estimate", разговор про конкретный Apple App Store ID или bundle. Не используй для: код-ревью продакт-кода компаний, разработки под iOS, операций над аккаунтом разработчика.
---

# app-intelligence

Анализ App Store / Google Play через **Appfigures Explorer**. Без авторизации, через два POST-эндпоинта. Revenue и downloads оценки доступны анонимно.

## Когда использовать

Когда пользователь задаёт **любой** из вопросов вида:

- «Сколько зарабатывает [приложение]?»
- «Найди топ приложений в нише [X], которые релизнулись в [период]»
- «Что у разработчика [Y] лучше всего перформит?»
- «Как ниша [Z] себя чувствует?» / «MoM по нише»
- «Покажи приложения по ключевому слову / бандлу / Apple ID»
- «Сравни iOS vs Google Play по [метрика]»
- «Сделай app intelligence отчёт по [app]»

Если контекст неоднозначен (например «расскажи про X»), тихо примените **default**: iOS App Store, worldwide, 30-day window. После выполнения спросите, нужен ли Google Play / отдельный отчёт сохранить файлом.

## Архитектура и инструменты

Источник правды — **`/market/explorer/_u/data/exs`** (listing с custom_meta) и **`/market/explorer/_u/data/exsc`** (агрегации). Полный API-справочник в `references/api.md`. Готовые DSL-сниппеты в `references/dsl-cookbook.md`. Алгоритмы анализа (MoM формула, ARPD, country breakdown) в `references/analysis-patterns.md`. Готовые DSL-фильтры по категориям App Store (Books, Games: Puzzle, Health & Fitness и т.д.) — в `references/categories.md`.

Для типовых запросов используй wrapper `scripts/query_exs.py` — он принимает DSL и параметры, возвращает чистый JSON и автоматически экранирует form-body. Это ОБЯЗАТЕЛЬНО для запросов, где DSL содержит вложенные кавычки.

Для рендера итогового отчёта используй `scripts/format_report.py`, который принимает выгрузку `/exs` и форматирует таблицы, country breakdown, MoM-блок. Можно работать и без него, если задача нестандартная.

## Алгоритм анализа

Делай в этом порядке:

### 1. Понять задачу
Раскрой запрос пользователя в три атрибута:
- **subject**: ниша / издатель / конкретный app / категория-окно
- **storefront**: `apple:ios` (default) или `google_play`
- **временное окно**: 30d (default), календарный месяц, год, или конкретный диапазон release_date

### 2. Размер выборки через `/exsc` (опционально, но желательно)
Перед тяжёлым `/exs` дёрни `/exsc?fields=release_date/stats` с тем же `q=`, чтобы узнать `count`. Если выборка >5000, сужай фильтр или предупреди пользователя что результаты будут урезаны.

### 3. Listing через `/exs`
Запрос с `fields=name,developer,stores_id,product_id,release_date,monetization_strategies,all_rating,all_rating_count,custom_meta` и подходящей `sort=` — обычно `-download_estimates_sum_30_days` для топа, `-release_date` для свежих. Параметр `count=` до 1000.

Если запрос про конкретный app — фильтруй `["match","refno",<APPLE_ID>]`. Это работает для Apple-приложений напрямую без промежуточных шагов.

### 4. Парсинг `custom_meta`
Каждая запись содержит массив `custom_meta` — по одному элементу на страну плюс `country=zz` (worldwide rollup).

Worldwide-ключевые метрики из `zz`-элемента:
- `download_estimates_sum_30_days` / `sum_365_days`
- `revenue_estimates_sum_30_days` / `sum_365_days`
- `*_monthly_change` / `*_daily_change` — **АБСОЛЮТНАЯ ДЕЛЬТА в $ или штуках**, НЕ процент

### 5. Расчёт метрик
- **MoM%** = `delta / (current - delta) * 100` (см. `references/analysis-patterns.md`)
- **ARPD** = revenue / downloads
- **365d avg/мес** = revenue_365 / 12 (для сравнения с 30d sum — выявляет всплески vs падения)
- **Доля страны** = country_30d_revenue / zz_30d_revenue

### 6. Отчёт
Используй `scripts/format_report.py` или сделай руками. **Структура** (придерживайся, не выдумывай новых разделов без необходимости):

```markdown
# 🎯 [Название отчёта]

## Основное
- App / Developer / Apple ID + URL / Release / Rating / Monetization

## Worldwide 30d
| Метрика | 30d | 365d | MoM | Prev 30d |
|---|---|---|---|---|
| Downloads | … | … | … | … |
| Revenue | … | … | … | … |
| ARPD | … |

## Топ-N стран по revenue 30d
[таблица]

## Выводы
- 2-4 коротких bullet с НЕОЧЕВИДНЫМИ наблюдениями (не пересказ цифр)
```

Для портфельных запросов добавь раздел «Структура портфеля» с распределением revenue по приложениям.

Для нишевых запросов — раздел «Динамика ниши» с подсчётом сколько растущих/падающих/стабильных по корректному MoM.

### 7. После выполнения — спросить про сохранение
В конце предложи: «Сохранить отчёт как файл (~/Desktop/<имя>.md) или оставить в чате?». Не делай оба автоматически.

## Подводные камни (критично!)

1. **Cloudflare фильтрует по UA**. Всегда передавай браузерный `User-Agent`. WebFetch не работает.
2. **Timestamp'ы в миллисекундах** (13 цифр).
3. **`*_change` = абсолютная дельта**, не процент. Использовать формулу выше.
4. **`zz` уже worldwide rollup** — не складывать с отдельными странами (двойной счёт).
5. **`fields=all` НЕ включает custom_meta** — для revenue использовать `*` или явный CSV с `custom_meta`.
6. **Future-scheduled релизы**: `sort=-release_date` даёт даты на 6 месяцев вперёд — Apple позволяет планировать.
7. **`all_rating` = звёзды × 10** (48 = 4.8★), `all_rating_count` = кол-во отзывов.
8. **`stores_id` для Apple = числовой App Store ID, для Google Play = bundle (string)**. `refno` у Apple = то же что stores_id, int.

## Для Google Play

Если пользователь явно просит Google Play, замени `apple:ios` на `google_play` в DSL `storefronts`-фильтре. Обратный лукап по bundle: `["match","sku","com.example.app"]` или `["match","bundle_id","com.example.app"]`.

Все остальные поля (custom_meta, revenue, downloads) идентично работают.

## Когда НЕ использовать этот skill

- Разработка iOS/Android приложений (нужен другой инструмент).
- Операции с аккаунтом разработчика App Store Connect.
- Маркетинговая стратегия / креативы (это не данные).
- Юридические вопросы по контенту.

## Уточняющие вопросы

Задавай их **только** если запрос реально неоднозначен (например, в нише сотни приложений — уточни жанр, или название издателя пишется по-разному — попроси Apple ID одного из его приложений). Иначе делай default-предположения и выполняй.
