import json
import os
import time
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
}

def extraer_datos_json_ld(html, url_origen, fuente, categoria):
    """Extrae título, ingredientes, tiempo y raciones desde el esquema JSON-LD."""
    soup = BeautifulSoup(html, "html.parser")
    scripts = soup.find_all("script", type="application/ld+json")

    for script in scripts:
        if not script.string:
            continue
        try:
            datos = json.loads(script.string)
            if isinstance(datos, dict) and "@graph" in datos:
                datos = datos["@graph"]
            if not isinstance(datos, list):
                datos = [datos]

            for item in datos:
                tipo = item.get("@type", "")
                if tipo == "Recipe" or (isinstance(tipo, list) and "Recipe" in tipo):
                    ingredientes = item.get("recipeIngredient", [])
                    if ingredientes:
                        return {
                            "fuente": fuente,
                            "categoria": categoria,
                            "titulo": item.get("name", "Sin título").strip(),
                            "url": url_origen,
                            "ingredientes": [ing.strip() for ing in ingredientes if ing.strip()],
                            "tiempo_total": item.get("totalTime", ""),
                            "raciones": str(item.get("recipeYield", "")),
                        }
        except (json.JSONDecodeError, TypeError):
            continue
    return None

def obtener_urls_directo_al_paladar():
    """Usa las rutas exactas de categorías y tags culinarios de Directo al Paladar."""
    dominio = "https://www.directoalpaladar.com"
    rutas_culinarias = {
        "Pescados y mariscos": "/tag/pescado",
        "Mariscos": "/tag/marisco",
        "Pollo": "/tag/pollo",
        "Recetas con Thermomix": "/categoria/recetas-con-thermomix",
        "Vegetarianas": "/categoria/recetas-vegetarianas",
        "Aperitivos": "/categoria/recetas-de-aperitivos",
        "Huevos": "/tag/huevos",
        "Postres": "/categoria/postres",
        "Recetas de Navidad": "/tag/recetas-de-navidad",
        "Horno": "/tag/horno",
        "Postres fáciles y rápidos": "/tag/postres-faciles-y-rapidos",
    }

    candidatas = []
    for nombre_cat, ruta in rutas_culinarias.items():
        url_cat = dominio + ruta
        try:
            resp = requests.get(url_cat, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            enlaces_cat = []
            for a in soup.find_all("a", href=True):
                href = urljoin(url_cat, a["href"]).split("#")[0].split("?")[0]
                if (
                    dominio in href
                    and "/categoria/" not in href
                    and "/tag/" not in href
                    and "/autor/" not in href
                    and href.count("/") >= 4
                ):
                    if href not in enlaces_cat:
                        enlaces_cat.append(href)
            # Tomamos hasta 25 enlaces por categoría para equilibrar todas
            for href in enlaces_cat[:25]:
                candidatas.append((href, nombre_cat))
            time.sleep(0.4)
        except Exception as e:
            print(f"  [!] Error leyendo {nombre_cat}: {e}")
    return candidatas

def obtener_urls_recetas_gratis():
    """Recorre las categorías principales de RecetasGratis incluyendo Pescado y Mariscos."""
    dominio = "https://recetasgratis.net"
    rutas_culinarias = {
        "Pescado": "/Recetas-de-Pescado-listado_receta-12_1.html",
        "Mariscos": "/Recetas-de-Mariscos-listado_receta-13_1.html",
        "Aperitivos y tapas": "/Recetas-de-Aperitivos-tapas-listado_receta-1_1.html",
        "Arroces y cereales": "/Recetas-de-Arroces-cereales-listado_receta-9_1.html",
        "Carne": "/Recetas-de-Carne-listado_receta-10_1.html",
        "Ensaladas": "/Recetas-de-Ensaladas-listado_receta-4_1.html",
        "Huevos y lácteos": "/Recetas-de-Huevos-lacteos-listado_receta-11_1.html",
        "Pasta": "/Recetas-de-Pasta-listado_receta-5_1.html",
        "Postres": "/Recetas-de-Postres-listado_receta-17_1.html",
        "Sopas y cremas": "/Recetas-de-Sopas-cremas-listado_receta-6_1.html",
    }

    candidatas = []
    for nombre_cat, ruta in rutas_culinarias.items():
        url_cat = dominio + ruta
        try:
            resp = requests.get(url_cat, headers=HEADERS, timeout=15)
            if resp.status_code != 200:
                continue
            soup = BeautifulSoup(resp.text, "html.parser")
            enlaces_cat = []
            for a in soup.find_all("a", href=True):
                href_completo = urljoin(url_cat, a["href"]).split("#")[0].split("?")[0]
                if "/receta-de-" in href_completo and href_completo.endswith(".html"):
                    if href_completo not in enlaces_cat:
                        enlaces_cat.append(href_completo)
            # Tomamos hasta 25 enlaces por categoría para equilibrar todas
            for href in enlaces_cat[:25]:
                candidatas.append((href, nombre_cat))
            time.sleep(0.4)
        except Exception as e:
            print(f"  [!] Error leyendo {nombre_cat}: {e}")
    return candidatas

def ejecutar_scraper():
    print("Iniciando extracción equilibrada de recetas (incluyendo Pescados y Mariscos)...\n")
    recetas_limpias = []
    urls_procesadas = set()
    limite_por_fuente = 220

    fuentes = [
        ("Directo al Paladar", obtener_urls_directo_al_paladar),
        ("RecetasGratis", obtener_urls_recetas_gratis),
    ]

    for nombre_fuente, funcion_urls in fuentes:
        print(f"Explorando fuente: {nombre_fuente}")
        candidatas = funcion_urls()
        print(f"  -> Encontrados {len(candidatas)} enlaces equilibrados por categoría.")

        contador_fuente = 0
        for url, categoria in candidatas:
            if contador_fuente >= limite_por_fuente:
                break
            if url in urls_procesadas:
                continue
            urls_procesadas.add(url)

            try:
                resp = requests.get(url, headers=HEADERS, timeout=15)
                if resp.status_code == 200:
                    receta = extraer_datos_json_ld(resp.text, url, nombre_fuente, categoria)
                    if receta:
                        recetas_limpias.append(receta)
                        contador_fuente += 1
                        print(f"     [{contador_fuente}/{limite_por_fuente}] ({categoria}) {receta['titulo']}")
                time.sleep(0.35)
            except Exception as e:
                print(f"     [!] Error procesando {url}: {e}")

        print(f"Total extraído de {nombre_fuente}: {contador_fuente} recetas.\n")

    ruta_salida = os.path.join("web", "recetas_cocina.json")
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)

    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(recetas_limpias, f, ensure_ascii=False, indent=2)

    print(f"Guardado completo: {len(recetas_limpias)} recetas únicas en {ruta_salida}")

if __name__ == "__main__":
    ejecutar_scraper()
