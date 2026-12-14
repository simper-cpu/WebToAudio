import asyncio
from pathlib import Path

from src.config import (
    BRONZE_DIR,
    LOG_FILE,
    MAX_CHUNK_CHARS,
    MAX_CONCURRENT_REQUESTS,
    MIN_CLEAN_CHARS,
    REQUEST_TIMEOUT,
    SILVER_DIR,
)
from src.ingestion.bronze_worker import BronzeWorker
from src.ingestion.crawler import DocLnCrawler
from src.transformation.silver_worker import SilverWorker
from src.transformation.text_cleaner import TextCleaner
from src.utils.logger_setup import get_logger


async def main():
    novel_url = "https://docln.sbs/truyen/7015-breakthrough-with-the-forbidden-master"
    novel_subpath = Path("docln") / "break-through-with-the-forbidden-master"

    bronze_folder = BRONZE_DIR / novel_subpath
    silver_folder = SILVER_DIR / novel_subpath

    pipeline_logger = get_logger(name="NovelPipeline", log_file=LOG_FILE)

    # --- TẦNG 1: BRONZE LAYER (INGESTION) ---
    docln_crawler = DocLnCrawler(timeout=REQUEST_TIMEOUT)
    try:
        pipeline_logger.info(f"Getting chapter list from: {novel_url}")
        all_urls = await docln_crawler.get_chapter_list(novel_url)
        pipeline_logger.info(f"Found {len(all_urls)} chapters.")

        bronze_worker = BronzeWorker(
            crawler=docln_crawler,
            output_dir=bronze_folder,
            logger=pipeline_logger,
            max_concurrent=MAX_CONCURRENT_REQUESTS,
        )
        await bronze_worker.run_batch(all_urls)
    except Exception as e:
        existing_files = list(bronze_folder.glob("chap_*.json")) if bronze_folder.exists() else []
        if existing_files:
            pipeline_logger.warning(
                f"Bỏ qua bước cào mạng ({e}). Tiếp tục chạy tầng Silver với {len(existing_files)} file Bronze có sẵn."
            )
        else:
            raise

    # --- TẦNG 2: SILVER LAYER (TRANSFORMATION & CLEANING) ---
    cleaner = TextCleaner(max_chunk_char=MAX_CHUNK_CHARS)
    silver_worker = SilverWorker(
        cleaner=cleaner,
        input_dir=bronze_folder,
        output_dir=silver_folder,
        logger=pipeline_logger,
        min_clean_chars=MIN_CLEAN_CHARS,
    )
    silver_worker.run_batch()


if __name__ == "__main__":
    asyncio.run(main())
