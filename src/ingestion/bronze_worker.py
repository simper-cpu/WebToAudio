import asyncio
from datetime import datetime, timezone
import hashlib
import json
import logging
from pathlib import Path
from src.ingestion.crawler import CrawlerMachine 
from src.config import MAX_CONCURRENT_REQUESTS


class BronzeWorker:
    def __init__(self, crawler: CrawlerMachine, output_dir: str, logger: logging.Logger, max_concurrent: int = MAX_CONCURRENT_REQUESTS):
        self.crawler = crawler
        self.logger = logger 
        self.semaphore = asyncio.Semaphore(max_concurrent)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok= True)

    def _get_filepath(self,index: int, url: str) -> Path:
        url_hash = hashlib.md5(url.encode("utf-8")).hexdigest()[:12]   
        return self.output_dir/f"chap_{index:04d}_{url_hash}.json"

    async def _process_single_url(self, index: int, url: str, toc_title: str = "") -> bool:
        file_path = self._get_filepath(index, url)
        
        if file_path.exists():
            if toc_title:
                try:
                    with open(file_path, mode="r", encoding="utf-8") as f:
                        existing_data = json.load(f)
                    if not existing_data.get("metadata", {}).get("title"):
                        existing_data.setdefault("metadata", {})["title"] = toc_title
                        with open(file_path, mode="w", encoding="utf-8") as f:
                            json.dump(existing_data, f, ensure_ascii=False, indent=2)
                        self.logger.info("Updated title for %s: %s", file_path.name, toc_title)
                except Exception as e:
                    self.logger.warning("Could not backfill title for %s: %s", file_path.name, e)
            self.logger.debug("File Exist: %s", file_path)
            return True
        async with self.semaphore:
            try:
                title, raw_content_html = await self.crawler.get_chapter_data(url)
                final_title = title or toc_title
                payload = {
                    "metadata": {
                        "chapter_index": index,
                        "title": final_title,
                        "url": url,
                        "crawled_at": datetime.now(timezone.utc).isoformat()
                    },
                    "raw_content_html": raw_content_html
                }
                with open(file_path, mode="w", encoding="utf-8") as f:
                    json.dump(payload, f, ensure_ascii=False, indent=2)
                self.logger.info("File saved successfully, path:%s", file_path)

            except Exception as e:
                self.logger.error(f"Error in chapter: {index} ({url}): {e}", exc_info = True)
                return False 
            return True 

    async def run_batch(self, chapters: list[str] | list[tuple[str, str]]):
        self.logger.info(f"Start the work at Bronze layer {len(chapters)} URL.")
        
        async with self.crawler:
            tasks = []
            for index, item in enumerate(chapters, start=1):
                if isinstance(item, tuple):
                    url, toc_title = item
                else:
                    url, toc_title = item, ""
                tasks.append(self._process_single_url(index, url, toc_title))
            results = await asyncio.gather(*tasks)

        successful_count = sum(results)
        self.logger.info(
            "Finished work in Bronze layer: %d/%d chapters downloaded successfully.",
            successful_count,
            len(chapters),
        )
