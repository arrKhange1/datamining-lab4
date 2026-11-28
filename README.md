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
python run_spider.py --spider news --keywords "life,love" --days 7 --output output/news.json
python run_spider.py --spider news --output output/news.csv
```

Товары (Playwright, ≥100 записей):

```bash
python run_spider.py --spider ecommerce --category "books" --stores "books.toscrape.com" --output output/prices.csv
python run_spider.py --spider ecommerce --output output/prices.json
```

## Что внутри

- `webscraper/spiders/news.py` — NewsSpider (SSR)
- `webscraper/spiders/ecommerce.py` — EcommerceSpider (Playwright)
- `webscraper/pipelines.py` — Cleaning / Validation / Duplication
- `run_spider.py` — CLI (`--spider`, `--keywords`, `--output`, …)
- retry для 429/5xx в `settings.py`

## Проверка результата

```bash
python -c "import json; print(len(json.load(open('output/news.json'))))"
wc -l output/prices.csv
```
