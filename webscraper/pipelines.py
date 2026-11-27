import ftfy
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem


class CleaningPipeline:
    """Исправление кодировок (ftfy) + strip / lower для текстовых полей."""

    TEXT_FIELDS = ("title", "summary", "store", "source")

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)

        for field in self.TEXT_FIELDS:
            value = adapter.get(field)
            if not value:
                continue
            text = ftfy.fix_text(str(value)).strip()
            # lower для нормализации (как в лекции)
            if field in ("title", "summary"):
                text = text.lower()
            adapter[field] = text

        price = adapter.get("price")
        if price is not None and price != "":
            adapter["price"] = str(price).strip()

        return item


class ValidationPipeline:
    """Проверка обязательных полей."""

    REQUIRED = ("title", "url")

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        for field in self.REQUIRED:
            if not adapter.get(field):
                raise DropItem(f"Missing {field}: {item}")
        return item


class DuplicationPipeline:
    """Удаление точных дубликатов по URL."""

    def __init__(self):
        self.seen_urls = set()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        url = adapter.get("url")
        if url in self.seen_urls:
            raise DropItem(f"Duplicate: {url}")
        self.seen_urls.add(url)
        return item
