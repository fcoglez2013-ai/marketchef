import requests
from bs4 import BeautifulSoup

url = "https://ahorramas.com"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "es-ES,es;q=0.9"
}

r = requests.get(url, headers=headers)
print("Status:", r.status_code)
print("Longitud HTML:", len(r.text))
soup = BeautifulSoup(r.text, "html.parser")
print("Título de la página:", soup.title.string if soup.title else "Sin título")
print("¿Hay product-tile?:", len(soup.select(".product-tile")))
print("Primeros 500 caracteres:\n", r.text[:500])
