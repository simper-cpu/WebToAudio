from curl_cffi.requests import AsyncSession
import asyncio
from bs4 import BeautifulSoup
import base64
import lxml 
import json

async def get_html(url):
    async with AsyncSession(impersonate="chrome") as session:
        response = await session.get(url, timeout = 10)
        if response.status_code != 200:
            raise Exception(f"Error getting page! Code: {response.status_code}")
        return response.text 

def extract_protected_data(html):
    soup = BeautifulSoup(html, "lxml")
    protected_div = soup.find("div", id = "chapter-c-protected" )
    if not protected_div:
        raise ValueError("Cant find chapter-c-protected")
    scheme = protected_div.get("data-s")
    key = protected_div.get("data-k")
    raw_chunk = protected_div.get("data-c")
    chunks_list = json.loads(raw_chunk)
    return scheme, key, chunks_list

def unshuffle_chunks(chunks_list: list[str]) -> list[str]:
    chunks_list.sort(key=lambda chunk: int(chunk[:4]))

    clean_b64_chunks = []
    for chunk in chunks_list:
        b64_payload = chunk[4:]
        clean_b64_chunks.append(b64_payload)
    return clean_b64_chunks

def decode_xor_chunk(b64_str: str, key: str) -> str:
    encrypt_bytes = base64.b64decode(b64_str)
    key_bytes = key.encode("utf-8")
    key_len = len(key_bytes)
    decrypted_bytes = bytearray()
    for i, b in enumerate(encrypt_bytes):
        k = key_bytes[i % key_len]
        xor_results = b ^ k 
        decrypted_bytes.append(xor_results)
    return decrypted_bytes.decode("utf-8")

async def main():
    url = "https://docln.sbs/ai-dich/22052-shadow-slave/c176713-chuong-1-con-ac-mong-bat-dau"
    raw_html = await get_html(url)
    scheme, key, chunks_list = extract_protected_data(raw_html)
    print(f"Algorithm: {scheme}, Key: {key}, Chunk len: {len(chunks_list)}")
    ordered_b64_chunks = unshuffle_chunks(chunks_list)
    decrypt_parts = []
    for chunk in ordered_b64_chunks:
        part_html = decode_xor_chunk(chunk, key)
        decrypt_parts.append(part_html)

    full_chapter_html = "".join(decrypt_parts)
    chapter_soup = BeautifulSoup(full_chapter_html, "lxml")
    clean_text = chapter_soup.get_text(separator = "\n")
    return clean_text

if __name__ == "__main__":
    clean_text = asyncio.run(main())
    print(clean_text)
    