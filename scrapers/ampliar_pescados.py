import json
import os
import time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from recetas_cocina import HEADERS, extraer_datos_json_ld

def buscar_merluza_dap():
    urls = [
        "https://directoalpaladar.com",
        "https://directoalpaladar.com",
        "https://directoalpaladar.com",
        "https://directoalpaladar.com",
    ]
    candidatas = []
    for url_cat in urls:
        try:
            resp = requests.get(url_cat, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            for a in soup.find_all("a", href=True):
                href = urljoin(url_cat, a["href"]).split("#")[0].split("?")[0]
                if (
                    "directoalpaladar.com" in href
                    and "merluza" in href.lower()
                    and "/tag/" not in href
                    and "/categoria/" not in href
                    and href.count("/") >= 4
                ):
                    if href not in candidatas:
                        candidatas.append(href)
            time.sleep(0.4)
        except Exception as e:
            print(f"[!] Error en DAP: {e}")
    return [("Directo al Paladar", "Pescados y mariscos", u) for u in candidatas]

def buscar_merluza_rg():
    urls = [
        "https://recetasgratis.net",
        "https://recetasgratis.net",
        "https://recetasgratis.net",
    ]
    candidatas = []
    for url_cat in urls:
        try:
            resp = requests.get(url_cat, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            for a in soup.find_all("a", href=True):
                href = urljoin(url_cat, a["href"]).split("#")[0].split("?")[0]
                if "/receta-de-" in href and "merluza" in href.lower() and href.endswith(".html"):
                    if href not in candidatas:
                        candidatas.append(href)
            time.sleep(0.4)
        except Exception as e:
            print(f"[!] Error en RecetasGratis: {e}")
    return [("RecetasGratis", "Pescado", u) for u in candidatas]

def ampliar():
    ruta_json = os.path.join("web", "recetas_cocina.json")
    with open(ruta_json, "r", encoding="utf-8") as f:
        recetas_existentes = json.load(f)

    urls_ya_guardadas = {r["url"] for r in recetas_existentes if "url" in r}
    print(f"Recetas actuales: {len(recetas_existentes)}")

    candidatas = buscar_merluza_dap() + buscar_merluza_rg()
    print(f"Enlaces reales de MERLUZA encontrados: {len(candidatas)}\n")

    nuevas = 0
    for fuente, categoria, url in candidatas:
        if url in urls_ya_guardadas:
            continue
        urls_ya_guardadas.add(url)

        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code == 200:
                receta = extraer_datos_json_ld(resp.text, url, fuente, categoria)
                if receta:
                    recetas_existentes.append(receta)
                    nuevas += 1
                    print(f"  [+{nuevas}] ({fuente}) {receta['titulo']}")
            time.sleep(0.35)
        except Exception as e:
            print(f"  [!] Error en {url}: {e}")

    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(recetas_existentes, f, ensure_ascii=False, indent=2)

    print(f"\n¡Listo! Se añadieron {nuevas} recetas nuevas de merluza. Total: {len(recetas_existentes)}")

if __name__ == "__main__":
    ampliar()
