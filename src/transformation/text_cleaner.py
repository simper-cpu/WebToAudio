import re 
from bs4 import BeautifulSoup 
import unicodedata
from src.config import MAX_CHUNK_CHARS

class TextCleaner:
    def __init__(self, max_chunk_char: int = MAX_CHUNK_CHARS):
        self.max_chunk_char = max_chunk_char 
        self.char_map = str.maketrans({"『": '"', "』": '"', "♪": None, "“": '"', "”": '"', "「": '"', "」": '"', "【": '"', "】": '"', "‘": "'", "’": "'", "\xa0": " ", "♡": None, "♫": None, "\u200b": None})
        self.note_pattern = re.compile(r"\[note\d+\]", flags = re.IGNORECASE)
        self.divider_pattern = re.compile(r"^[\s\-―—─–=~～\*_]{2,}$", flags = re.MULTILINE)
        self.credit_pattern = re.compile(
            r"^\s*(?:trans|translator|edit|editor|beta|pr|proofread|dịch|dịch giả|biên tập)\s*:.{0,80}$",
            flags=re.IGNORECASE | re.MULTILINE,
        )
        self.multi_quote_pattern = re.compile(r'"{2,}')
        self.multi_space_pattern = re.compile(r"[ \t]+")

    @staticmethod 
    def strip_html(raw_html : str) -> str:
        if not raw_html:
            return ""
        soup = BeautifulSoup(raw_html, "lxml")
        tag_to_strip_list = soup.find_all(["img", "script", "style"])
        for tag in tag_to_strip_list:
            tag.decompose()
        text = soup.get_text(separator="\n")
        return text 

    def clean_text(self, raw_text: str) -> str:
        if not raw_text:
            return ""
        #chuan hoa tieng Viet theo dang NFC
        text = unicodedata.normalize("NFC", raw_text)
        #xoa the [note..] 
        text = self.note_pattern.sub("", text)
        #doi cac ky tu dac biet nhu map tren init 
        text = text.translate(self.char_map)
        #xoa cac dong ke phan canh va dong credit nhom dich (Trans: ...)
        text = self.divider_pattern.sub("", text)
        text = self.credit_pattern.sub("", text)
        #thu gon nhieu dau """" va nhieu dau cach 
        text = self.multi_quote_pattern.sub('"', text)
        text = self.multi_space_pattern.sub(" ", text)

        #cat khoang trang thua 
        lines = [lines.strip() for lines in text.splitlines()]
        clean_lines = [line for line in lines if line]
        return "\n".join(clean_lines)

    def chunk_text(self, clean_text: str) -> list[str] :
        if not clean_text:
            return []
        paragraphs = clean_text.split("\n")
        chunks = []
        current_bucket = []
        current_len = 0
        for para in paragraphs:
            if not current_bucket :
                current_bucket.append(para)
                current_len = len(para)
            elif current_len + len(para) < self.max_chunk_char:
                current_bucket.append(para)
                current_len += len(para)
            else :
                chunk = "\n".join(current_bucket)
                chunks.append(chunk)
                current_bucket = [para] 
                current_len = len(para)
        if current_bucket:
            chunk = "\n".join(current_bucket)
            chunks.append(chunk)
        return chunks

    def process(self, raw_html: str, title: str = "") -> tuple[str, list[str]]:
        raw_text = self.strip_html(raw_html)
        clean_text = self.clean_text(raw_text)

        if title and clean_text:
            clean_title = unicodedata.normalize("NFC", title).strip()
            if clean_title:
                first_line = clean_text.split("\n", 1)[0].strip()
                if clean_title.lower() not in first_line.lower():
                    heading = clean_title if clean_title[-1] in ".!?…" else f"{clean_title}."
                    clean_text = f"{heading}\n{clean_text}"

        chunks = self.chunk_text(clean_text)
        return clean_text, chunks

