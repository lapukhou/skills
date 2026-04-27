# DSL Cookbook — готовые `q=` для типовых задач

Все примеры — значение **form-параметра `q=`** для `/exs` и `/exsc`. Передавать через `--data-urlencode "q=…"`, иначе сломается экранирование.

## Базовые блоки

### Только iOS
```json
["match","storefronts",["and","apple:ios"]]
```

### Только Google Play
```json
["match","storefronts",["and","google_play"]]
```

### Один конкретный app по Apple ID
```json
["match","refno",6751584800]
```

### Один app по Google Play bundle
```json
["match","sku","com.whatsapp"]
```
(альтернативно `bundle_id`)

### Окно дат релиза (timestamps в ms)
```json
["match","release_date",["range",1772323200000,1775001600000]]
```

### Только app с непустыми загрузками за 30d
```json
["match","download_estimates_sum_30_days",["range",1,99999999]]
```

### Только подписочные
```json
["match","monetization_strategies",["or","subscriptions"]]
```

### Только paid (платные)
```json
["match","is_paid",true]
```

### Поиск по названию
```json
["match","name","brain"]
```
Полнотекстовое содержит-поиск, токенизированное.

### Издатель (один токен)
```json
["match","developer",["and","AIBY"]]
```

### Издатель (несколько слов)
```json
["match","developer",["and","DPM","APPS"]]
```
Все токены должны присутствовать в строке. Для уникальности добавляйте больше токенов.

## Композиции (and/or/not)

### iOS + окно дат + подписки
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","release_date",["range",1772323200000,1775001600000]],
  ["match","monetization_strategies",["or","subscriptions"]]
]
```

### iOS + конкретный издатель + ненулевая выручка
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","developer",["and","AIBY"]],
  ["match","download_estimates_sum_30_days",["range",1,99999999]]
]
```

### iOS + категория Health & Fitness + brain
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","name","brain"],
  ["match","categories.main",6017]
]
```
(категории смотри по `categories: {main, all[]}`)

## Готовые рецепты

### "Топ нового за месяц по downloads, iOS, ненулевые"
DSL:
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","release_date",["range",FROM_MS,TO_MS]],
  ["match","download_estimates_sum_30_days",["range",1,99999999]]
]
```
Сортировка: `sort=-download_estimates_sum_30_days`
Поля: `fields=name,developer,stores_id,product_id,release_date,custom_meta`

### "Все app конкретного издателя"
DSL:
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","developer",["and","<developer_first_token>"]]
]
```
Сортировка: `sort=-download_estimates_sum_30_days` (топ) или `-release_date` (новые)
Поля: `fields=name,developer,stores_id,release_date,monetization_strategies,custom_meta`

⚠️ Если издатель имеет много "однофамильцев" (как DPM APPS LP — много "DPM*"), используй больше токенов: `["and","DPM","APPS"]`. Финально фильтруй на стороне клиента по точному имени.

### "Подписочные app в нише"
DSL:
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","name","<keyword>"],
  ["match","monetization_strategies",["or","subscriptions"]]
]
```

### "Только app присутствующие на одном сторе" (не портированы)
DSL:
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","num_storefronts",1]
]
```

### "Sub-apps только с ratings >= 4.0 (40 в шкале × 10)"
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","monetization_strategies",["or","subscriptions"]],
  ["match","all_rating",["range",40,50]],
  ["match","all_rating_count",["range",100,99999999]]
]
```

### Исключение значений через `not`

Чтобы **исключить** значения, оборачивай `match` в `not`. Внутри `match` используй `or` для перечисления нескольких исключаемых значений:

```json
["and", ["not", ["match", "categories.all", ["or", 6021, 16021]]]]
```
→ "категории.all НЕ содержит ни 6021, ни 16021".

**Правило:** `not` всегда оборачивает целое выражение `["match", field, value]`, а не само значение.

#### Примеры исключений

**iOS, без категории Games (6014):**
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["not",["match","categories.all",["or",6014]]]
]
```

**iOS, исключить конкретного издателя:**
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["not",["match","developer",["and","AIBY"]]]
]
```

**iOS, исключить несколько категорий сразу:**
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["not",["match","categories.all",["or",6014,6018,6021]]]
]
```

**iOS, только не-бесплатные (paid):**
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["not",["match","is_paid",false]]
]
```

## Расчёт миллисекундных границ месяца

В Python:
```python
from datetime import datetime, timezone
def month_window_ms(year, month):
    start = datetime(year, month, 1, tzinfo=timezone.utc)
    end = datetime(year + (month==12), (month%12)+1, 1, tzinfo=timezone.utc)
    return int(start.timestamp()*1000), int(end.timestamp()*1000)
```

Готовые на 2025-2026:
- 2025-12: 1764547200000 — 1767225600000
- 2026-01: 1767225600000 — 1769904000000
- 2026-02: 1769904000000 — 1772323200000
- 2026-03: 1772323200000 — 1775001600000
- 2026-04: 1775001600000 — 1777593600000
- 2026-05: 1777593600000 — 1780272000000

## Фильтр по категории App Store

Используй `["match","categories.all",["or",ID1,ID2,...]]`. У каждой категории несколько ID-вариантов (iPad/Mac/TV/Watch имеют свои нумерации) — все доступные ID собраны в **`references/categories.md`**.

Пример: топ Health & Fitness iOS-приложений:
```json
["and",
  ["match","storefronts",["and","apple:ios"]],
  ["match","categories.all",["or",57,1014,6013,12007,16013,86013]]
]
```

## Известные ограничения

- Параметр `genre` в DSL не работает; используй `categories.all` (см. выше).
- Сортировка работает только по корневым полям (не по полям внутри `custom_meta`). Сортировку по revenue делайте клиентом после выгрузки.
- Текстовый поиск `["match","name","X"]` ищет токены целиком, регистронезависимо. Не поддерживает wildcards.
- Поля `revenue_*` на корне записи отсутствуют — только в `custom_meta` (см. analysis-patterns).
