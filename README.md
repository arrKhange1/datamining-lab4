# datamining-lab4

Лабораторная работа 4: предварительная обработка веб-данных  
Scrapy + Playwright, pipelines (очистка / валидация / дедуп), CLI.

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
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
python run_spider.py --spider ecommerce --keywords "rpg,indie" --output output/prices.json
```

## Что внутри

- `webscraper/spiders/news.py` — NewsSpider (SSR, habr.com)
- `webscraper/spiders/ecommerce.py` — EcommerceSpider (Playwright, store.steampowered.com)
- `webscraper/pipelines.py` — Cleaning / Validation / Duplication
- `run_spider.py` — CLI (`--spider`, `--keywords`, `--output`, …)
- retry для 429/5xx в `settings.py`


