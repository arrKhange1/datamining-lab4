"""EcommerceSpider — реальный магазин Steam (Playwright, динамический каталог)."""

from __future__ import annotations

from urllib.parse import quote_plus

import scrapy
from scrapy_playwright.page import PageMethod

from webscraper.items import ProductItem


def _abort_heavy(request) -> bool:
    return request.resource_type in {"image", "media", "font"}


class EcommerceSpider(scrapy.Spider):
    name = "ecommerce"
    allowed_domains = ["store.steampowered.com", "steampowered.com"]

    custom_settings = {
        "DOWNLOAD_HANDLERS": {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        "PLAYWRIGHT_BROWSER_TYPE": "chromium",
        "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
        "PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT": 60_000,
        "PLAYWRIGHT_ABORT_REQUEST": _abort_heavy,
        "ROBOTSTXT_OBEY": False,
        "CONCURRENT_REQUESTS": 1,
        "DOWNLOAD_DELAY": 1.0,
        "CLOSESPIDER_ITEMCOUNT": 120,
        "RETRY_TIMES": 2,
    }

    def __init__(self, keywords=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.keywords = (
            [k.strip().lower() for k in keywords.split(",") if k.strip()]
            if keywords
            else []
        )
        self._max_pages = 8  # ~25 игр на странице → ≥100

    def start_requests(self):
        # все страницы сразу — не зависим от цепочки после таймаута
        for page in range(1, self._max_pages + 1):
            yield self._page_request(page)

    async def start(self):
        for request in self.start_requests():
            yield request

    def _page_request(self, page: int):
        url = f"https://store.steampowered.com/search/?category1=998&page={page}"
        if self.keywords:
            # поиск Steam по словам; клиентский фильтр ниже — OR по title
            url += f"&term={quote_plus(' '.join(self.keywords))}"
        return scrapy.Request(
            url,
            meta={
                "playwright": True,
                "playwright_page_goto_kwargs": {
                    "wait_until": "domcontentloaded",
                    "timeout": 60_000,
                },
                "playwright_page_methods": [
                    PageMethod("wait_for_selector", "a.search_result_row", timeout=30_000),
                ],
                "steam_page": page,
            },
            callback=self.parse,
            errback=self.errback,
            dont_filter=True,
        )

    def errback(self, failure):
        self.logger.error("Request failed: %s", failure)

    def parse(self, response):
        page = response.meta.get("steam_page", 1)

        rows = response.css("a.search_result_row")
        if not rows:
            self.logger.warning("No products on page %s (%s)", page, response.url)
            return

        for row in rows:
            title = row.css("span.title::text").get()
            url = row.attrib.get("href")
            price_el = row.css(".discount_final_price::text, .search_price::text").getall()
            price = " ".join(p.strip() for p in price_el if p.strip()) or ""

            rating = ""
            summary = row.css(".search_review_summary")
            if summary:
                classes = summary.attrib.get("class", "")
                for token in classes.split():
                    if token in {"positive", "mixed", "negative"}:
                        rating = token
                        break
                tip = summary.attrib.get("data-tooltip-html") or ""
                if tip and not rating:
                    rating = tip.split("<br>")[0].strip()

            if not title or not url:
                continue

            title = title.strip()
            if self.keywords and not any(k in title.lower() for k in self.keywords):
                continue

            yield ProductItem(
                title=title,
                price=price,
                rating=rating,
                url=url.split("?")[0],
                store="steampowered.com",
            )
