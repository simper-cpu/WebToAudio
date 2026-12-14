"""Parse HTML, normalize Vietnamese Unicode, chunk text, and save JSON to Silver storage."""
import json 
import logging 
from pathlib import Path 
from datetime import datetime, timezone
from src.transformation.text_cleaner import TextCleaner 
from collections import Counter
from src.config import MIN_CLEAN_CHARS
from src.utils.hashing import generate_content_hash 

class SilverWorker:
    def __init__(self, cleaner: TextCleaner, input_dir : str | Path, output_dir: str | Path, logger: logging.Logger, min_clean_chars: int = MIN_CLEAN_CHARS):
        self.cleaner = cleaner 
        self.logger = logger
        self.min_clean_chars = min_clean_chars
        self.input_dir = Path(input_dir)
        if not self.input_dir.exists():
            raise FileNotFoundError("Loi khong tim duoc duong dan dau vao.")
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents= True, exist_ok= True)

    @staticmethod
    def _validate_input(bronze_data: dict) -> bool :
        metadata = bronze_data.get("metadata")
        raw_html = bronze_data.get("raw_content_html")
        if not metadata or not raw_html:
            return False
        url = metadata.get("url", "")
        if "minh-hoa" in url.lower():
            return False
        return True 

    def _validate_output(self, clean_text: str, chunks: list[str]) ->bool :
        if not chunks or len(clean_text) < self.min_clean_chars:
            return False
        return True
    @staticmethod
    def _is_unchanged(silver_path: Path, new_hash: str) -> bool :
        if not silver_path.exists():
            return False
        try:
            with open(silver_path, mode="r", encoding="utf-8") as f:
                old_data = json.load(f)
                old_hash = old_data.get("metadata", {}).get("content_hash")
                return old_hash == new_hash
        except Exception:
            return False

    def _process_single_file(self, bronze_path: Path) ->str:
        try:
            with open(bronze_path, mode="r", encoding="utf-8") as f:
                bronze_data = json.load(f)
            if self._validate_input(bronze_data) == False:
                self.logger.info(f"Duong dan {bronze_path.name}: dau vao dang co van de, se bo qua.")
                return "SKIPPED"
            title = bronze_data["metadata"].get("title", "")
            clean_text, chunks = self.cleaner.process(bronze_data["raw_content_html"], title=title)
            if self._validate_output(clean_text, chunks) == False:  
                self.logger.warning(f"Duong dan {bronze_path.name}: chuong qua ngan sau khi loc.")
                return "SKIPPED"
            silver_path = self.output_dir / bronze_path.name
            new_hash = generate_content_hash(clean_text)
            if self._is_unchanged(silver_path, new_hash) == True:
                self.logger.debug(f"data o {bronze_path} khong thay doi, bo qua.")
                return "UNCHANGED"
            payload = {
                "metadata" : {
                    **bronze_data["metadata"], 
                    "cleaned_at" : datetime.now(timezone.utc).isoformat(),
                    "char_count" : len(clean_text),
                    "chunk_count": len(chunks),
                    "content_hash": new_hash,
                },
                "clean_text": clean_text,
                "tts_chunks": chunks,
            }
            with open(silver_path, mode="w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent = 2)
            self.logger.info(f"da luu thanh cong file {silver_path}")
            return "SUCCESS"
        except Exception as e:
            self.logger.error(f"Loi {e} o file: {bronze_path}")
            return "FAILED"

    def run_batch(self):
        files = sorted(self.input_dir.glob("chap_*.json"))
        self.logger.info(f"bat dau chay tang silver voi {len(files)} file.")
        stats = Counter()
        for file_path in files:
            ket_qua = self._process_single_file(file_path)
            stats[ket_qua] += 1
        self.logger.info(f"Co {stats["SUCCESS"]} file duoc loc thanh cong, {stats["SKIPPED"]} file bi bo qua, {stats["UNCHANGED"]} file giu nguyen va {stats["FAILED"]} file bi loi.")
    
            




    
