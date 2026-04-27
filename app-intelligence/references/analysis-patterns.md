# Analysis patterns — формулы и структуры отчётов

## Worldwide vs страны

`custom_meta` — массив. `country=zz` всегда worldwide-агрегат, **не складывать** с отдельными странами.

```python
def ww(record, key):
    """Достать worldwide-метрику из custom_meta."""
    z = next((x for x in (record.get('custom_meta') or [])
              if x.get('country')=='zz'), None)
    return (z or {}).get(key, 0) or 0
```

## MoM% — самый важный паттерн

`*_monthly_change` и `*_daily_change` — **абсолютная дельта** (в долларах для revenue, в штуках для downloads). НЕ процент.

**Никогда не отображайте сырое значение `*_change` как «% MoM».** Это самая частая ошибка при работе с Appfigures.

```python
def mom_pct(current, delta):
    """Корректный MoM%: delta — абсолютная дельта от того же поля."""
    prev = current - delta
    return (delta / prev * 100) if prev > 0 else 0
```

Пример: если `revenue_estimates_sum_30_days = 273955` и `revenue_estimates_monthly_change = 21`, то prev = 273934, MoM = +0.008%, а не +21%. С другой стороны: если `monthly_change = 38070` при `30d = 58093`, то prev = $20K, MoM = +190% — реальный взрыв.

## ARPD (revenue per download)

```python
arpd = revenue_30d / downloads_30d if downloads_30d else 0
```

Грубая прокси-метрика юнит-экономики. Нормальный диапазон:
- `< $0.50` — ad-driven / широкая аудитория, плохая конверсия
- `$0.50 – $3` — средняя freemium-модель
- `$3 – $20` — премиум-подписочная модель
- `> $20` — узкая ниша / high-LTV (профессионалы, B2B, collector market)

ARPD сильно варьируется по странам — в одной разбивке US/JP/CH могут быть в 3-5× выше Бразилии/Индии.

## 365d avg/мес как baseline

Для оценки "всплеск или норма" сравнивайте `30d` с `(365d - 30d) / 11`:

```python
avg_11mo = (rev_365 - rev_30) / 11 if rev_365 > rev_30 else 0
ratio = rev_30 / avg_11mo if avg_11mo else 0
# ratio > 1.5 = всплеск
# ratio = 0.8..1.2 = норма
# ratio < 0.7 = просадка
```

Это прокси, потому что прямого `prev_30d` нет — но даёт интуицию по тренду.

## Country breakdown

Для отчёта по одному app:

```python
countries = sorted(
    [c for c in record['custom_meta'] if c.get('country') and c['country'] != 'zz'],
    key=lambda x: x.get('revenue_estimates_sum_30_days', 0) or 0,
    reverse=True
)
```

Концентрация revenue:
- Доля топ-страны = top1_rev / zz_rev. >40% = "single-country app", <20% = "globally distributed".
- Если топ-3 стран дают >70% — компании-цели для маркетинга узкие.

Аномалии:
- Низкие downloads + высокий revenue в стране = премиум-сегмент (CH, IL, NO часто такие)
- Высокие downloads + низкий revenue = маркетинг тестит без монетизации (BR, MX, IN типично)

## Структура портфеля издателя

Паттерн "Парето" — обычно 1 app даёт 50-80% портфеля:

```python
total_rev = sum(ww(a, 'revenue_estimates_sum_30_days') for a in apps)
top_share = ww(apps[0], 'revenue_estimates_sum_30_days') / total_rev * 100
```

Маркеры здоровья:
- `top_share > 80%` → cash-cow зависимость (риск)
- `top_share 30-50%` → диверсифицированный
- Кол-во apps с rev > $1K ÷ всего → "hit rate" портфеля
- Растущие vs мёртвые с релизом >12 мес назад → продуктивность студии

## Динамика ниши

Корректный способ оценить, "взрывается ли ниша":

```python
growing = [a for a in apps if mom_pct(rev_30, delta_rev) > 10 and rev_30 > 1000]
falling = [a for a in apps if mom_pct(rev_30, delta_rev) < -10 and rev_30 > 1000]
flat = [a for a in apps if -10 <= mom_pct(rev_30, delta_rev) <= 10 and rev_30 > 1000]
```

Если top-5 лидеров **flat или вниз**, а растёт пара мелких — ниша **зрелая, идёт ротация**, не взрывной рост.

Если top-5 синхронно растут на >50% MoM — реальный сезонный/виральный всплеск.

## Шаблоны отчётов

### Один app — deep dive
```markdown
# 🎯 [Название]

**[Subtitle]** · [URL]
**Developer:** [name] (страна) · **Release:** [date] · **Rating:** [stars]★ × [count]
**Monetization:** [strategies]

## Worldwide 30d
| | 30d | 365d | MoM% | Prev 30d |
|---|---:|---:|---:|---:|
| Downloads | … | … | … | … |
| Revenue | … | … | … | … |
| ARPD | … | — | — | — |

## Топ-N стран по revenue
[таблица]

## Наблюдения
- [Что НЕОБЫЧНО — не пересказ цифр]
- [Что узнаёт аналитик при беглом взгляде]
```

### Топ-релизов за период
```markdown
# 🏆 Топ iOS-релизов [период]

**Всего в выборке:** [N] приложений (с непустыми загрузками)

| # | Release | Rev 30d | DL 30d | Apple ID | Name · Developer |
|---|---|---:|---:|---|---|
[топ-15-20]

## Победитель — [Name]
[deep-dive из шаблона выше]

## Паттерны
- [Что заметно: жанры, страны, размеры команд]
```

### Портфель издателя
```markdown
# 🏭 [Publisher] — iOS Portfolio

**Apps:** [N] · **Run rate:** ~$[Xm]/год
| | 30d | 365d |
|---|---:|---:|
| Revenue | … | … |
| Downloads | … | — |

## Топ performers
[таблица]

## Структура
- Cash cow: [%] revenue от одного app
- Hit rate: [Y из N] апп'ов делают >$1K/мес

## Где сейчас момент
[1-2 апп с реальным MoM ростом]
```

### Анализ ниши
```markdown
# 🔍 [Niche] — состояние

**В индексе:** [N] iOS подписочных приложений с "[keyword]" в названии
**Суммарно:** $[X]M/мес, $[Y]M/год

## Топ-15
[таблица с MoM%]

## Динамика
- Растёт >10% MoM: [N] апп
- Падает >10% MoM: [N] апп
- Стабильно: [N] апп

## Кто в моменте
[1-3 app с реальным взрывом]

## Кто проседает
[1-3 app с просадкой]
```

## Подсчёт MoM в одном проходе

```python
import json, urllib.request, urllib.parse

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36'

def fetch_exs(q, fields, sort=None, count=100):
    body = urllib.parse.urlencode({'q': q}).encode()
    qs = f'fields={urllib.parse.quote(fields, safe=",*")}&count={count}'
    if sort: qs += f'&sort={urllib.parse.quote(sort)}'
    url = f'https://appfigures.com/market/explorer/_u/data/exs?{qs}'
    req = urllib.request.Request(url, data=body,
        headers={'User-Agent': UA, 'Content-Type': 'application/x-www-form-urlencoded'})
    return json.load(urllib.request.urlopen(req))

def enrich(record):
    """Добавляет worldwide-метрики на верхний уровень."""
    z = next((x for x in (record.get('custom_meta') or []) if x.get('country')=='zz'), {})
    rec = dict(record)
    rec['rev_30d'] = z.get('revenue_estimates_sum_30_days', 0) or 0
    rec['rev_365d'] = z.get('revenue_estimates_sum_365_days', 0) or 0
    rec['dl_30d'] = z.get('download_estimates_sum_30_days', 0) or 0
    delta_r = z.get('revenue_estimates_monthly_change', 0) or 0
    delta_d = z.get('download_estimates_monthly_change', 0) or 0
    prev_r = rec['rev_30d'] - delta_r
    prev_d = rec['dl_30d'] - delta_d
    rec['mom_rev'] = (delta_r / prev_r * 100) if prev_r > 0 else 0
    rec['mom_dl']  = (delta_d / prev_d * 100) if prev_d > 0 else 0
    rec['arpd']    = (rec['rev_30d'] / rec['dl_30d']) if rec['dl_30d'] else 0
    return rec
```
