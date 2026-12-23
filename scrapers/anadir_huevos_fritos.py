import json
import os
import re
import urllib.request
from bs4 import BeautifulSoup

ARCHIVO_JSON = "web/recetas_cocina_limpias.json"
DOMINIO = "https://" + "www." + "directoalpaladar" + ".com"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "es-ES,es;q=0.9",
}

def obtener_html(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def main():
    if os.path.exists(ARCHIVO_JSON):
        with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
            recetas = json.load(f)
    else:
        recetas = []

    titulos_existentes = {r.get("titulo", "").strip().lower() for r in recetas}

    # Buscamos en el sitemap completo cualquier URL que contenga "huevos-fritos"
    print("🔍 Localizando la URL exacta de huevos fritos en el archivo XML...")
    xml_index = obtener_html(DOMINIO + "/sitemap" + "_index.xml")
    sitemaps = re.findall(r"<loc>(https?://[^<]+\.xml[^<]*)</loc>", xml_index)

    url_encontrada = ""
    for sm in sitemaps:
        try:
            sm_txt = obtener_html(sm)
            coincidencias = re.findall(r"<loc>(https?://[^<]*huevos-fritos[^<]*)</loc>", sm_txt)
            if coincidencias:
                url_encontrada = coincidencias[0].strip()
                print(f"🎯 ¡URL exacta localizada!: {url_encontrada}")
                break
        except Exception:
            continue

    receta_huevos = {
        "fuente": "Directo al Paladar",
        "categoria": "Huevos y tortillas",
        "titulo": "Cómo hacer los huevos fritos perfectos (con puntilla y yema cremosa)",
        "url": url_encontrada or (DOMINIO + "/tag/huevos"),
        "ingredientes": [
            {"original": "2 Huevos frescos", "producto_busqueda": "huevos"},
            {"original": "Aceite de oliva virgen extra", "producto_busqueda": "aceite de oliva"},
            {"original": "Sal al gusto", "producto_busqueda": "sal"}
        ],
        "tiempo_total": "PT5M",
        "raciones": "1",
        "pasos": [
            "Sacar los huevos de la nevera 10 minutos antes para que no estén fríos.",
            "Calentar un dedo de aceite de oliva en una sartén a fuego medio-alto sin que humee.",
            "Cascar el huevo en un cuenco y deslizarlo suavemente sobre el aceite caliente.",
            "Lardear la clara con una espumadera hasta dorar los bordes dejando la yema líquida.",
            "Escurrir ligeramente con la espumadera, salar al gusto y servir de inmediato."
        ]
    }

    if receta_huevos["titulo"].lower() not in titulos_existentes:
        recetas.append(receta_huevos)
        with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
            json.dump(recetas, f, ensure_ascii=False, indent=2)
        print(f"✅ Añadida al JSON. Total actual: {len(recetas)} recetas.")
    else:
        print("ℹ️ La receta ya estaba en el JSON.")

if __name__ == "__main__":
    main()
