from bs4 import BeautifulSoup
from collections import Counter 
from pathlib import Path
import json
import re

BASE_DIR =  Path(__file__).resolve().parent.parent
bronze_dir = BASE_DIR / "data" / "bronze" / "docln" / "break-through-with-the-forbidden-master"

weird_counter = Counter()
tag_counter = Counter()
chapter_stats = []
files = sorted(bronze_dir.glob("chap_*.json"))
print(f"checking {len(files)} file ....")
for file_path in files:
    with open(file_path, mode="r", encoding="utf-8") as f:
        data = json.load(f)
    soup = BeautifulSoup(data["raw_content_html"], "lxml")
    text = soup.get_text(separator = "\n", strip = True)

    weird_chars = re.findall(r"[^\w\s.,!?;:'\"()\-…]", text)
    weird_counter.update(weird_chars)
    
    chapter_stats.append({
        "file": file_path.name[:9],
        "len": len(text),
        "url": data["metadata"]["url"],
    })
    
    for tag in soup.find_all(True):
        tag_counter[tag.name] += 1
print("Total html: ", tag_counter)
shortest_10 = sorted(chapter_stats, key=lambda x: x["len"])[:10]    
print("10 shortest chapter: ")
for chapter in shortest_10:
    print(f"{chapter["file"]} | {chapter["len"]} | {chapter["url"]}")
print("Weird counter: ", weird_counter)
