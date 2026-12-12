# datamining-lab4

Лабораторная работа 4: предварительная обработка веб-данных  
Scrapy + Playwright, pipelines (очистка / валидация / дедуп), CLI.

## Источники данных

- **Новости (SSR):** [habr.com](https://habr.com/ru/articles/) — статьи с заголовком, датой, URL, кратким текстом
- **Товары (Playwright):** [store.steampowered.com](https://store.steampowered.com/search/) — игры с названием, ценой, рейтингом, URL

## Установка

Нужен **Python 3.13** (Scrapy 2.16 ломается на 3.15: нет `ssl.PROTOCOL_TLSv1`).

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
playwright install chromium
```

## Запуск

Новости (SSR, ≥100 записей):

```bash
python run_spider.py --spider news --keywords "python,linux" --output output/news.json
python run_spider.py --spider news --output output/news.csv
```

Товары (Playwright, ≥100 записей):

```bash
python run_spider.py --spider ecommerce --output output/prices.csv
python run_spider.py --spider ecommerce --keywords "horror" --output output/prices.json
```

## Что внутри

- `webscraper/spiders/news.py` — NewsSpider (SSR, habr.com)
- `webscraper/spiders/ecommerce.py` — EcommerceSpider (Playwright, store.steampowered.com)
- `webscraper/pipelines.py` — Cleaning / Validation / Duplication
- `run_spider.py` — CLI (`--spider`, `--keywords`, `--output`, …)
- retry для 429/5xx в `settings.py`


