import json
import os
import re
import time
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup

ARCHIVO_JSON = "web/recetas_cocina_limpias.json"
DOMINIO = "https://directoalpaladar.com"

TAGS = [
    "huevos", "pollo", "postres", "horno", "pescado", "carne",
    "legumbres", "pasta", "arroz", "patatas", "ensaladas",
    "verduras", "recetas-faciles-y-rapidas", "tortilla-de-patatas",
    "croquetas", "gazpacho", "lentejas", "salsas", "guisos"
]

PAGINAS_POR_TAG = 3  # Recorre página 1, 2 y 3 de cada etiqueta

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "es-ES,es;q=0.9",
}

def obtener_html(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def limpiar_ingrediente_busqueda(texto_original):
    limpio = texto_original.lower()
    limpio = re.sub(r"\b\d+([.,]\d+)?\s*(g|gr|kg|ml|l|cl|dl|cc|unidades?|ud|cucharadas?|cucharaditas?|teaspoon|tablespoon|dientes?|hojas?|latas?|pizca|chorrito|al gusto)\b", "", limpio)
    limpio = re.sub(r"^\d+([.,]\d+)?\s+", "", limpio)
    limpio = re.sub(r"\(.*?\)", "", limpio)
    limpio = re.sub(r"[^a-záéíóúñ\s]", " ", limpio)
    return re.sub(r"\s+", " ", limpio).strip()

def limpiar_pasos(pasos_raw):
    pasos_limpios = []
    for p in pasos_raw:
        texto = p.get("text", "") if isinstance(p, dict) else str(p)
        texto = BeautifulSoup(texto, "html.parser").get_text(" ", strip=True)
        texto = re.sub(r"\s+", " ", texto).strip()
        if len(texto) > 10:
            pasos_limpios.append(texto)
    return pasos_limpios

def extraer_receta(url, cat_defecto="General"):
    html = obtener_html(url)
    soup = BeautifulSoup(html, "html.parser")

    # PLAN A: Datos estructurados Schema.org Recipe (JSON-LD)
    for script in soup.find_all("script", type="application/ld+json"):
        if not script.string:
            continue
        try:
            data = json.loads(script.string)
            items = data if isinstance(data, list) else data.get("@graph", [data])
            for item in items:
                tipo = item.get("@type")
                if tipo == "Recipe" or (isinstance(tipo, list) and "Recipe" in tipo):
                    titulo = item.get("name", "").strip()
                    ings_raw = item.get("recipeIngredient", [])
                    ingredientes = []
                    for i in ings_raw:
                        orig = BeautifulSoup(str(i), "html.parser").get_text(" ", strip=True)
                        if orig:
                            ingredientes.append({
                                "original": orig,
                                "producto_busqueda": limpiar_ingrediente_busqueda(orig) or orig.lower()
                            })
                    pasos = limpiar_pasos(item.get("recipeInstructions", []))
                    tiempo = item.get("totalTime", "")
                    raciones_raw = item.get("recipeYield", "")
                    if isinstance(raciones_raw, list):
                        raciones_raw = raciones_raw[0] if raciones_raw else ""
                    raciones = re.sub(r"[^\d]", "", str(raciones_raw)) or "4"
                    cat_schema = item.get("recipeCategory", cat_defecto)
                    cat_final = cat_schema[0] if isinstance(cat_schema, list) and cat_schema else (cat_schema or cat_defecto)

                    if titulo and ingredientes and pasos:
                        return {
                            "fuente": "Directo al Paladar",
                            "categoria": cat_final,
                            "titulo": titulo,
                            "url": url,
                            "ingredientes": ingredientes,
                            "tiempo_total": tiempo,
                            "raciones": raciones,
                            "pasos": pasos
                        }
        except Exception:
            continue

    # PLAN B: Lectura directa del HTML (para artículos de trucos/recetas básicas sin JSON-LD)
    h1 = soup.find("h1")
    if not h1:
        return None
    titulo = h1.get_text(" ", strip=True)

    ingredientes = []
    pasos = []

    for h2 in soup.find_all(["h2", "h3"]):
        txt_h2 = h2.get_text(" ", strip=True).lower()
        if "ingrediente" in txt_h2:
            ul = h2.find_next("ul")
            if ul:
                for li in ul.find_all("li"):
                    orig = li.get_text(" ", strip=True)
                    if orig and len(orig) < 120:
                        ingredientes.append({
                            "original": orig,
                            "producto_busqueda": limpiar_ingrediente_busqueda(orig) or orig.lower()
                        })
        elif any(k in txt_h2 for k in ["cómo hacer", "como hacer", "elaboración", "preparación"]):
            siguiente = h2.find_next_sibling()
            while siguiente and siguiente.name not in ["h2", "h3"]:
                if siguiente.name == "p":
                    txt_p = siguiente.get_text(" ", strip=True)
                    if len(txt_p) > 20:
                        pasos.append(txt_p)
                elif siguiente.name in ["ol", "ul"]:
                    for li in siguiente.find_all("li"):
                        txt_li = li.get_text(" ", strip=True)
                        if len(txt_li) > 15:
                            pasos.append(txt_li)
                siguiente = siguiente.find_next_sibling()

    if titulo and len(ingredientes) >= 2 and len(pasos) >= 1:
        return {
            "fuente": "Directo al Paladar",
            "categoria": cat_defecto,
            "titulo": titulo,
            "url": url,
            "ingredientes": ingredientes,
            "tiempo_total": "",
            "raciones": "4",
            "pasos": pasos[:10]
        }

    return None

def recolectar_enlaces(url_pagina, urls_vistas):
    encontrados = []
    html = obtener_html(url_pagina)
    soup = BeautifulSoup(html, "html.parser")
    for a in soup.find_all("a", href=True):
        href = urllib.parse.urljoin(DOMINIO, a["href"]).split("#")[0].split("?")[0]
        if href.startswith(DOMINIO) and "/tag/" not in href and "/categoria/" not in href and "/autor/" not in href:
            partes = href.replace(DOMINIO, "").strip("/").split("/")
            if len(partes) == 2 and len(partes[1]) > 8:
                if href not in urls_vistas:
                    urls_vistas.add(href)
                    encontrados.append(href)
    return encontrados

def main():
    if os.path.exists(ARCHIVO_JSON):
        with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
            recetas = json.load(f)
    else:
        recetas = []

    urls_existentes = {r.get("url", "").split("#")[0] for r in recetas}
    titulos_existentes = {r.get("titulo", "").strip().lower() for r in recetas}
    print(f"📦 Recetas previas cargadas: {len(recetas)}")

    urls_vistas = set(urls_existentes)
    candidatos = []

    for tag in TAGS:
        cat_bonita = tag.replace("-", " ").capitalize()
        for pag in range(1, PAGINAS_POR_TAG + 1):
            url_tag = f"{DOMINIO}/tag/{tag}" if pag == 1 else f"{DOMINIO}/tag/{tag}/page/{pag}"
            try:
                nuevos = recolectar_enlaces(url_tag, urls_vistas)
                for u in nuevos:
                    candidatos.append((u, cat_bonita))
                print(f"🏷️ {tag} (pág {pag}): +{len(nuevos)} enlaces nuevos")
                time.sleep(0.6)
            except Exception:
                break

    print(f"\n🔎 Analizando {len(candidatos)} enlaces candidatos nuevos...")
    anadidas = 0

    for idx, (url, cat_bonita) in enumerate(candidatos, 1):
        try:
            receta = extraer_receta(url, cat_bonita)
            if receta and receta["titulo"].strip().lower() not in titulos_existentes:
                recetas.append(receta)
                titulos_existentes.add(receta["titulo"].strip().lower())
                anadidas += 1
                print(f"[{anadidas}] ✅ ({receta['categoria']}) {receta['titulo']}")

                if anadidas % 25 == 0:
                    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
                        json.dump(recetas, f, ensure_ascii=False, indent=2)
            elif idx % 30 == 0:
                print(f"   ... revisados {idx}/{len(candidatos)} enlaces ...")
            time.sleep(0.5)
        except Exception:
            continue

    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(recetas, f, ensure_ascii=False, indent=2)

    print(f"\n🎉 ¡Rastreo completado! Se añadieron {anadidas} recetas nuevas. Total actual: {len(recetas)} recetas.")

if __name__ == "__main__":
    main()
