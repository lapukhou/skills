# Appfigures — рабочий справочник

Reverse-инженеринг `appfigures.com/market/explorer`. Достаточно **одного** эндпоинта (`/exs`) для практически всех задач + `/exsc` для быстрой разведки.

- Публично, без auth — нужен только браузерный `User-Agent` (Cloudflare фильтрует по fingerprint, `python-requests` и WebFetch блокируются).
- Revenue, downloads и поведенческие тренды доступны анонимно через массив `custom_meta` внутри `/exs`.

## Эндпоинты

| # | URL | Метод | Назначение |
|---|---|---|---|
| 1 | `/market/explorer/_u/data/exs` | POST | **Главный**: listing + DSL-фильтр + `custom_meta` с revenue по странам |
| 2 | `/market/explorer/_u/data/exsc` | POST | **Разведка**: агрегации (count/min/max/avg/sum) над тем же индексом |

Хост: `appfigures.com` (не `app.appfigures.com`).

---

## 1. `/exs` — главный инструмент ⭐⭐⭐

```bash
curl -X POST 'https://appfigures.com/market/explorer/_u/data/exs?fields=name,stores_id,product_id,custom_meta&sort=-download_estimates_sum_30_days&count=10' \
  -H 'user-agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36' \
  -H 'content-type: application/x-www-form-urlencoded' \
  --data-urlencode 'q=["and",["match","storefronts",["and","apple:ios"]]]'
```

### Query-параметры

| Параметр | Значение |
|---|---|
| `fields` | CSV списка полей. `*` = все 93 (с `custom_meta`). `all` = curated 46 (БЕЗ `custom_meta`!). |
| `sort` | `-<поле>` = desc. Работают: `-release_date`, `-added_date`, `-updated_date`, `-download_estimates_sum_30_days`, `-all_rating`, `-all_rating_count`, `-importance`. |
| `count` | До 1000 записей/страница. |
| `page` | Пагинация (1..N). |

### DSL фильтров (form-body `q=`)

Вложенные JSON-массивы `[op, ...args]`.

- **Операторы:** `and`, `or`, `not`, `match`
- **Значение в `match`:** литерал / `["and", ...]` / `["or", ...]` / `["range", from, to]`

```json
["and", ["match", "storefronts", ["and", "apple:ios"]]]                       // iOS only
["and", ["match", "refno", 6751584800]]                                       // по Apple ID (заменяет /products/apple/<id>)
["match", "release_date", ["range", 1774915200000, 1777593600000]]            // окно дат (ms)
["match", "download_estimates_sum_30_days", ["range", 1, 99999999]]           // отсечь нули
["match", "num_storefronts", 1]                                               // только на 1 сторе
["match", "monetization_strategies", ["or", "subscriptions"]]                 // sub-apps only
["match", "developer", ["and", "AIBY"]]                                       // издатель (один токен)
["match", "developer", ["and", "DPM", "APPS"]]                                // издатель из двух слов
["match", "name", "brain"]                                                    // содержит "brain"
```

### Полный каталог полей Explorer-индекса (93 через `fields=*`)

**Идентификаторы (10):**
| Поле | Описание |
|---|---|
| `product_id` | Внутренний Appfigures ID (int) |
| `stores_id` | Apple App Store ID / Google Play bundle |
| `refno` | Alias для stores_id у Apple (int) |
| `sku` | Bundle ID (часто null) |
| `bundle_id` | Явный bundle (`com.openai.chat`) |
| `store` | `"apple"`, `"google_play"` |
| `storefronts` | `["apple:ios"]`, `["google_play"]` и т.п. |
| `type` | `"app"`, `"in-app"` |
| `entity_type` | Обычно `"product"` |
| `active` | `true`/`false` |

**Метаданные (15):** `name`, `subtitle`, `developer`, `developer_id`, `developer_country`, `developer_email`, `developer_site`, `publisher_id`, `icon`, `screenshots`, `version`, `version_required`, `view_url`, `support_url`, `copyright`, `primary_description`, `release_notes`, `release_date`, `added_date`, `updated_date`

**Классификация (9):** `categories` (`{main, all[]}`), `num_categories`, `iab_categories_v1`, `num_iab_categories_v1`, `content_rating` (`"4+"`, `"12+"`, `"17+"`), `recommended_age`, `top_developer`, `editors_choice`, `rank_join`

**Тех.детали (17):** `sdks`, `all_sdks`, `num_sdks`, `num_all_sdks`, `all_permissions`, `num_all_permissions`, `permission_groups`, `num_permission_groups`, `download_size`, `devices`, `num_devices`, `langs`, `localized_langs`, `num_langs`, `num_localized_langs`, `countries`, `num_countries`, `watch_compatible`, `has_voice_control`, `num_storefronts`

**Монетизация (10):** `prices` (`[{country, currency, price}]`), `num_prices`, `us_price`, `is_paid`, `has_inapps`, `has_ads`, `has_subscriptions`, `monetization_strategies` (`["inapps","ads","subscriptions"]`), `monetization_slug`, `num_monetization_strategies`, `ad_observed`

**Рейтинги (4):** `all_rating` (звёзды × 10, 48 = 4.8★), `all_rating_count`, `version_rating`, `version_rating_count`

**Агрегаты на корне:** `downloads` (обычно null), `download_estimates_sum_30_days`, `download_estimates_average_30_days`, `importance` (Appfigures popularity-score 0–2293), `num_screenshots`. **Revenue полей на корне НЕТ — только в `custom_meta`.**

**Демография (8):** `inferred_female_percent`, `inferred_gender_classification` (`"leans_male"`, `"leans_female"`, `"even_demographic"`), `inferred_age_classification` (доминирующая группа), `inferred_age_18_to_24_percent`, `inferred_age_25_to_34_percent`, `inferred_age_35_to_49_percent`, `inferred_age_50_to_64_percent`, `inferred_age_65_and_older_percent`

**Связи (6):** `similar` (`[{related_id, storefronts, score, ratings_score}]`), `num_similar`, `exact` (то же app в других сторах), `num_exact`, `other_storefronts`, `num_other_storefronts`

**Локализация:** `meta` (`[{primary_description, release_notes, …}]` по языкам)

**Служебное:** `custom_meta` ⬇️

### 🎯 `custom_meta` — revenue и downloads ПО СТРАНАМ

Массив объектов. Каждый элемент = одна страна. `country=zz` — worldwide rollup.

| Поле элемента | Описание |
|---|---|
| `country` | ISO-2 или `"zz"` (worldwide) |
| `download_estimates_sum_30_days` | Загрузки за 30 дней |
| `download_estimates_average_30_days` | Среднесуточно (30d / 30) |
| `download_estimates_sum_365_days` | Загрузки за 365 дней |
| `download_estimates_daily_change` | ⚠️ **Абсолютная дельта в штуках** (не %) |
| `download_estimates_monthly_change` | ⚠️ **Абсолютная дельта в штуках** (не %) |
| `revenue_estimates_sum_30_days` | Revenue $ за 30 дней |
| `revenue_estimates_average_30_days` | Среднесуточно |
| `revenue_estimates_sum_365_days` | Revenue $ за 365 дней |
| `revenue_estimates_daily_change` | ⚠️ **Абсолютная дельта в $** |
| `revenue_estimates_monthly_change` | ⚠️ **Абсолютная дельта в $** |

### ⚠️ `*_change` — это АБСОЛЮТНАЯ ДЕЛЬТА, НЕ ПРОЦЕНТ

Поля `*_daily_change` и `*_monthly_change` возвращают **абсолютное изменение в единицах метрики** (доллары для revenue, штуки для downloads). Значения легко принять за проценты — не делайте так. Значения ниже −100 и выше +1000 распространены.

**Формула правильного MoM%:**
```python
delta = cm[zz]['revenue_estimates_monthly_change']
current = cm[zz]['revenue_estimates_sum_30_days']
previous = current - delta
mom_pct = (delta / previous * 100) if previous > 0 else 0
```

### Парсинг worldwide (jq)

```bash
jq '.results[] | {name,
  rev_30d: (.custom_meta[] | select(.country=="zz") | .revenue_estimates_sum_30_days),
  dl_30d:  (.custom_meta[] | select(.country=="zz") | .download_estimates_sum_30_days)
}'
```

---

## 2. `/exsc` — агрегации (разведка)

```bash
curl -X POST 'https://appfigures.com/market/explorer/_u/data/exsc?fields=release_date/stats' \
  -H 'user-agent: Mozilla/5.0 ...' \
  -H 'content-type: application/x-www-form-urlencoded' \
  --data-urlencode 'q=["and",["match","storefronts",["and","apple:ios"]]]'
```

Тот же DSL в `q=`. `fields=<поле>/stats` возвращает `{count, min, max, avg, sum, min_as_string, max_as_string, avg_as_string, sum_as_string}`.

### Когда использовать

- **Размер ниши** перед тяжёлым `/exs` — `count` мгновенно
- **Окно дат**: `release_date/stats` → min/max → когда появилась ниша, есть ли future-scheduled
- **Объём рынка**: sum по `download_estimates_sum_30_days`
- **Pre-flight**: не тащить 50K записей если фильтр недостаточно узкий
- **Сравнение сегментов**: avg `all_rating` в двух нишах за два curl'а

### Ограничения

- Агрегирует только корневые поля. `revenue_estimates_*` живут внутри `custom_meta` — `/exsc` их не видит. Сумму revenue по сегменту приходится считать клиентом из `/exs`.
- Только `min/max/avg/sum/count` — нет гистограмм/перцентилей/top-N.
- Невалидное имя поля молча возвращает `count=0` — список валидных проверять через `/exs?fields=*`.

---

## Подводные камни

1. **Cloudflare фильтрует по UA/TLS:** без `user-agent` — 403. `python-requests` и WebFetch блокируются. Curl с дефолтным UA проходит, но лучше явно передать браузерный.
2. **Timestamp'ы — в миллисекундах** (13 цифр). `date -u -d '2026-03-01' +%s000` (GNU) или `date -ju -f '%Y-%m-%d' '2026-03-01' +%s000` (macOS).
3. **`fields=all` НЕ включает `custom_meta`** — для revenue использовать `fields=*` или явный CSV с `custom_meta`.
4. **Future-scheduled релизы:** Apple позволяет запланировать релиз вперёд, потому `sort=-release_date` даёт сначала даты на 6 месяцев в будущем.
5. **`zz` vs ISO-коды в `custom_meta`:** `zz` уже worldwide rollup, не складывать с отдельными странами — двойной счёт.
6. **`*_change` — абсолютная дельта**, не процент (см. формулу выше).
7. **`all_rating` — это звёзды × 10**, т.е. `48` = 4.8★.
8. **`stores_id` для Apple = числовой App Store ID; для Google Play = bundle (string).** `refno` у Apple — то же, что `stores_id`, int.

---

## Готовые пайплайны

### Один app по Apple ID → revenue по странам
```bash
APPLE='6751584800'
curl -X POST "https://appfigures.com/market/explorer/_u/data/exs?fields=name,developer,custom_meta" \
  -H 'user-agent: Mozilla/5.0 ...' \
  -H 'content-type: application/x-www-form-urlencoded' \
  --data-urlencode "q=[\"and\",[\"match\",\"refno\",${APPLE}]]"
```

### Топ iOS-релизов за календарный месяц
```bash
# ms-окно марта 2026: 1772323200000 .. 1775001600000
curl -X POST 'https://appfigures.com/market/explorer/_u/data/exs?fields=name,stores_id,product_id,release_date,developer,custom_meta&sort=-download_estimates_sum_30_days&count=500' \
  -H 'user-agent: Mozilla/5.0 ...' \
  -H 'content-type: application/x-www-form-urlencoded' \
  --data-urlencode 'q=["and",["match","storefronts",["and","apple:ios"]],["match","release_date",["range",1772323200000,1775001600000]],["match","download_estimates_sum_30_days",["range",1,99999999]]]'
```

### Все приложения конкретного издателя
```bash
curl -X POST 'https://appfigures.com/market/explorer/_u/data/exs?fields=name,release_date,monetization_strategies,custom_meta&sort=-download_estimates_sum_30_days&count=100' \
  -H 'user-agent: Mozilla/5.0 ...' \
  -H 'content-type: application/x-www-form-urlencoded' \
  --data-urlencode 'q=["and",["match","storefronts",["and","apple:ios"]],["match","developer",["and","AIBY"]]]'
```

### Подписочные app'ы в узкой тематике
```bash
curl -X POST 'https://appfigures.com/market/explorer/_u/data/exs?fields=name,developer,custom_meta&sort=-download_estimates_sum_30_days&count=200' \
  -H 'user-agent: Mozilla/5.0 ...' \
  -H 'content-type: application/x-www-form-urlencoded' \
  --data-urlencode 'q=["and",["match","storefronts",["and","apple:ios"]],["match","name","brain"],["match","monetization_strategies",["or","subscriptions"]]]'
```

### Размер ниши одной командой (без выгрузки записей)
```bash
curl -X POST 'https://appfigures.com/market/explorer/_u/data/exsc?fields=release_date/stats' \
  -H 'user-agent: Mozilla/5.0 ...' \
  -H 'content-type: application/x-www-form-urlencoded' \
  --data-urlencode 'q=["and",["match","storefronts",["and","apple:ios"]],["match","name","brain"],["match","monetization_strategies",["or","subscriptions"]]]'
```
→ `count: 605` мгновенно.
