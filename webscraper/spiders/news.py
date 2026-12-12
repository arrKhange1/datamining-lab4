"""NewsSpider — статический SSR-сайт (quotes.toscrape.com как лента «статей»)."""

from __future__ import annotations

import hashlib

import scrapy

from webscraper.items import NewsItem


class NewsSpider(scrapy.Spider):
    name = "news"
    allowed_domains = ["quotes.toscrape.com"]

    def __init__(self, keywords=None, days=7, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.keywords = [k.strip().lower() for k in keywords.split(",")] if keywords else []
        self.days = int(days) if days else 7

    def start_requests(self):
        yield scrapy.Request(
            "https://quotes.toscrape.com/",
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
        for quote in response.css("div.quote"):
            title = quote.css("span.text::text").get()
            author = quote.css("small.author::text").get()
            tags = quote.css("div.tags a.tag::text").getall()
            summary = ", ".join(tags) if tags else ""

            if self.keywords:
                blob = " ".join([title or "", author or "", summary]).lower()
                if not any(k in blob for k in self.keywords):
                    continue

            digest = hashlib.md5((title or "").encode("utf-8")).hexdigest()[:12]
            url = f"https://quotes.toscrape.com/quote/{digest}/"

            yield NewsItem(
                title=title,
                date=f"days_back<={self.days}",
                url=url,
                summary=f"{author}: {summary}" if author else summary,
                source="quotes.toscrape.com",
            )

        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse, errback=self.errback)
