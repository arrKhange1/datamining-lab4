"""NewsSpider — реальный SSR: статьи Habr."""

from __future__ import annotations

import re

import scrapy

from webscraper.items import NewsItem


class NewsSpider(scrapy.Spider):
    name = "news"
    allowed_domains = ["habr.com"]

    custom_settings = {
        "ROBOTSTXT_OBEY": True,
        "DOWNLOAD_DELAY": 0.75,
        "CLOSESPIDER_ITEMCOUNT": 120,
    }

    def __init__(self, keywords=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.keywords = [k.strip().lower() for k in keywords.split(",")] if keywords else []

    def start_requests(self):
        yield scrapy.Request(
            "https://habr.com/ru/articles/",
            callback=self.parse,
            errback=self.errback,
        )

    async def start(self):
        for request in self.start_requests():
            yield request

    def errback(self, failure):
        self.logger.error("Request failed: %s", failure)

    def _page_number(self, url: str) -> int:
        m = re.search(r"/page(\d+)/?", url)
        return int(m.group(1)) if m else 1

    def parse(self, response):
        for article in response.css("article.tm-articles-list__item"):
            link = article.css("a.tm-title__link")
            title = " ".join(link.css("::text").getall()).strip() if link else None
            href = link.attrib.get("href") if link else None
            url = response.urljoin(href) if href else None
            date = article.css("time::attr(datetime)").get() or ""
            hubs = [
                h.strip().rstrip("*").strip()
                for h in article.css(".tm-publication-hub__link ::text").getall()
                if h and h.strip() and h.strip() != "*"
            ]
            lead = article.css("div.article-formatted-body ::text").getall()
            lead_text = " ".join(t.strip() for t in lead if t.strip())[:500]
            summary = lead_text or (", ".join(hubs) if hubs else "")

            if self.keywords:
                blob = " ".join([title or "", summary, " ".join(hubs)]).lower()
                if not any(k in blob for k in self.keywords):
                    continue

            if not title or not url:
                self.logger.warning("Skip incomplete article on %s", response.url)
                continue

            yield NewsItem(
                title=title,
                date=date,
                url=url,
                summary=summary,
                source="habr.com",
            )

        page_num = self._page_number(response.url)
        next_href = response.css(
            f'a.tm-pagination__page[href*="/page{page_num + 1}/"]::attr(href)'
        ).get()
        if next_href:
            yield response.follow(next_href, callback=self.parse, errback=self.errback)
