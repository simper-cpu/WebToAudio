import re 
from bs4 import BeautifulSoup 
import unicodedata

class TextCleaner:
    def __init__(self, max_chunk_char: int = 1800):
        self.max_chunk_char = max_chunk_char 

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
