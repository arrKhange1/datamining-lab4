#!/usr/bin/env python3
"""CLI для запуска пауков Scrapy."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run web scraping spiders")
    parser.add_argument(
        "--spider",
        required=True,
        choices=["news", "ecommerce"],
        help="Spider to run",
    )
    parser.add_argument(
        "--keywords",
        help="Keywords for news spider (comma-separated)",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Days back for news",
    )
    parser.add_argument(
        "--category",
        help="Category for ecommerce spider",
    )
    parser.add_argument(
        "--stores",
        help="Stores for ecommerce (comma-separated)",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Output file (JSON or CSV)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    fmt = "json" if out.suffix.lower() == ".json" else "csv"
    settings = get_project_settings()
    settings.set(
        "FEEDS",
        {
            str(out): {
                "format": fmt,
                "encoding": "utf-8",
                "overwrite": True,
            }
        },
        priority="cmdline",
    )

    process = CrawlerProcess(settings)

    if args.spider == "news":
        from webscraper.spiders.news import NewsSpider

        process.crawl(NewsSpider, keywords=args.keywords, days=args.days)
    else:
        from webscraper.spiders.ecommerce import EcommerceSpider

        process.crawl(
            EcommerceSpider,
            category=args.category or "",
            stores=args.stores or "",
        )

    process.start()
    if not out.exists():
        print(f"Output file was not created: {out}", file=sys.stderr)
        return 1
    print(f"Saved: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
