from bs4 import BeautifulSoup
from curl_cffi.requests import AsyncSession
import lxml
import json
import asyncio
import requests

def get_html(url):
    response = requests.get(url, timeout=10)
    return response.text

def inspect_html(html):
    soup = BeautifulSoup(html, "lxml")
    protected_div = soup.find("div", id="chapter-c-protected")
    print("Danh sách thuộc tính:", protected_div.attrs.keys())
    print("data-s:", protected_div.get("data-s"))
    print("data-k:", protected_div.get("data-k"))
    print("Mẫu data-c (200 ký tự đầu):")
    for chunk in json.loads(protected_div.get("data-c"[:400])):
        print(chunk)

response = get_html("https://docln.sbs/ai-dich/22052-shadow-slave/c176713-chuong-1-con-ac-mong-bat-dau")
inspect_html(response)

    