import html
import json
import os
import re
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-ES,es;q=0.9",
}

def limpiar_texto_paso(texto):
    texto = html.unescape(str(texto))
    texto = re.sub(r"<[^>]+>", " ", texto)
    texto = re.sub(r"^\d+[\.\)\-]\s*", "", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto

def extraer_pasos_completos(html_contenido, url):
    soup = BeautifulSoup(html_contenido, "html.parser")
    pasos_limpios = []

    # 1. Intentar desde JSON-LD (buscando text, name o description)
    for script in soup.find_all("script", type="application/ld+json"):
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
                    instrucciones = item.get("recipeInstructions", [])
                    if isinstance(instrucciones, str):
                        for linea in instrucciones.split("\n"):
                            limpio = limpiar_texto_paso(linea)
                            if len(limpio) > 10:
                                pasos_limpios.append(limpio)
                    elif isinstance(instrucciones, list):
                        for paso in instrucciones:
                            if isinstance(paso, str):
                                limpio = limpiar_texto_paso(paso)
                                if len(limpio) > 10:
                                    pasos_limpios.append(limpio)
                            elif isinstance(paso, dict):
                                texto_bruto = paso.get("text") or paso.get("description") or paso.get("name") or ""
                                if texto_bruto:
                                    limpio = limpiar_texto_paso(texto_bruto)
                                    if len(limpio) > 10:
                                        pasos_limpios.append(limpio)
                                elif "itemListElement" in paso:
                                    for sub in paso["itemListElement"]:
                                        if isinstance(sub, dict):
                                            t_sub = sub.get("text") or sub.get("name") or ""
                                            limpio = limpiar_texto_paso(t_sub)
                                            if len(limpio) > 10:
                                                pasos_limpios.append(limpio)
        except (json.JSONDecodeError, TypeError):
            continue

    if pasos_limpios:
        return pasos_limpios

    # 2. Respaldo HTML específico para RecetasGratis (bloques div.apartado)
    if "recetasgratis.net" in url:
        for apartado in soup.select("div.apartado"):
            # Ignorar apartados que no son pasos (como ingredientes o comentarios)
            if apartado.find("div", class_="ingrediente") or not apartado.find("div", class_="orden"):
                continue
            parrafos = [limpiar_texto_paso(p.get_text()) for p in apartado.find_all("p")]
            texto_paso = " ".join([p for p in parrafos if len(p) > 10])
            if texto_paso:
                pasos_limpios.append(texto_paso)

    return pasos_limpios

def completar_pasos_faltantes():
    ruta_json = os.path.join("web", "recetas_cocina.json")
    with open(ruta_json, "r", encoding="utf-8") as f:
        recetas = json.load(f)

    pendientes = [r for r in recetas if not r.get("pasos")]
    print(f"Revisando {len(pendientes)} recetas que aún no tenían pasos...\n")

    recuperadas = 0
    for i, receta in enumerate(pendientes, 1):
        url = receta.get("url", "")
        if not url:
            continue
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code == 200:
                pasos = extraer_pasos_completos(resp.text, url)
                receta["pasos"] = pasos
                if pasos:
                    recuperadas += 1
                print(f"[{i}/{len(pendientes)}] {receta['titulo'][:45]}... -> {len(pasos)} pasos")
        except Exception as e:
            print(f"[{i}/{len(pendientes)}] Error en {url}: {e}")

        time.sleep(0.4)

    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(recetas, f, ensure_ascii=False, indent=2)

    total_con_pasos = sum(1 for r in recetas if r.get("pasos"))
    print(f"\nListo: se recuperaron {recuperadas} más. Total con pasos: {total_con_pasos}/{len(recetas)}")

if __name__ == "__main__":
    completar_pasos_faltantes()
