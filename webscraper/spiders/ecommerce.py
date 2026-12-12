"""EcommerceSpider — каталог товаров через Playwright (books.toscrape.com)."""

from __future__ import annotations

import scrapy
from scrapy_playwright.page import PageMethod

from webscraper.items import ProductItem


class EcommerceSpider(scrapy.Spider):
    name = "ecommerce"
    allowed_domains = ["books.toscrape.com"]

    custom_settings = {
        "DOWNLOAD_HANDLERS": {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        "PLAYWRIGHT_BROWSER_TYPE": "chromium",
        "PLAYWRIGHT_LAUNCH_OPTIONS": {"headless": True},
        # books.toscrape robots может ограничивать — для учебной лабы отключаем
        "ROBOTSTXT_OBEY": False,
        "CONCURRENT_REQUESTS": 4,
        "DOWNLOAD_DELAY": 0.25,
        "CLOSESPIDER_ITEMCOUNT": 120,
    }

    def __init__(self, category="", stores="", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.category = (category or "").strip().lower()
        self.stores = [s.strip() for s in stores.split(",") if s.strip()] if stores else ["books.toscrape.com"]

    def start_requests(self):
        yield scrapy.Request(
            "https://books.toscrape.com/",
            meta={
                "playwright": True,
                "playwright_page_methods": [
                    PageMethod("wait_for_selector", "article.product_pod"),
                    PageMethod("wait_for_timeout", 300),
                ],
            },
            callback=self.parse,
            errback=self.errback,
        )

    async def start(self):
        # Scrapy 2.13+: start() вместо start_requests; в 2.20 start_requests уже не зовут
        for request in self.start_requests():
            yield request

    def errback(self, failure):
        self.logger.error("Request failed: %s", failure)

    def parse(self, response):
        for product in response.css("article.product_pod"):
            title = product.css("h3 a::attr(title)").get() or product.css("h3 a::text").get()
            href = product.css("h3 a::attr(href)").get()
            url = response.urljoin(href) if href else None
            price = product.css("p.price_color::text").re_first(r"[\d.]+")
            rating_cls = product.css("p.star-rating::attr(class)").get() or ""
            rating = ""
            for token in rating_cls.split():
                if token.lower() in {"one", "two", "three", "four", "five"}:
                    rating = token.lower()
                    break

            store = self.stores[0] if self.stores else "books.toscrape.com"
            yield ProductItem(
                title=title,
                price=price,
                rating=rating,
                url=url,
                store=store,
            )

        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(
                next_page,
                meta={
                    "playwright": True,
                    "playwright_page_methods": [
                        PageMethod("wait_for_selector", "article.product_pod"),
                    ],
                },
                callback=self.parse,
                errback=self.errback,
            )
