import gzip
import html
import json
import re
import shutil
import time
import unicodedata
import urllib.request
from pathlib import Path

RUTA_JSON = Path("web/recetas_cocina_limpias.json")
RESPALDO = Path("web/recetas_cocina_limpias_respaldo.json")

SITEMAPS_INDICE = [
    "https://www.directoalpaladar.com/recipe/sitemap.xml",
    "https://www.directoalpaladar.com/categoria/recetas-de-carnes-y-aves/sitemap.xml",
    "https://www.directoalpaladar.com/categoria/recetas-de-pescados-y-mariscos/sitemap.xml",
    "https://www.directoalpaladar.com/categoria/recetas-de-legumbres-y-verduras/sitemap.xml",
    "https://www.directoalpaladar.com/categoria/recetas-de-arroces/sitemap.xml",
    "https://www.directoalpaladar.com/categoria/recetas-de-pasta/sitemap.xml",
    "https://www.directoalpaladar.com/categoria/recetas-de-sopas-y-cremas/sitemap.xml",
    "https://www.directoalpaladar.com/categoria/recetas-de-huevos-y-tortillas/sitemap.xml",
    "https://www.directoalpaladar.com/tag/marmitako/sitemap.xml",
    "https://www.directoalpaladar.com/tag/marmitaco/sitemap.xml",
    "https://www.directoalpaladar.com/tag/bonito-del-norte/sitemap.xml",
]

# Deja la lista vacía [] para ampliar en general o añade palabras sin tildes
PALABRAS_LOTE = [
    "entrecot", "chuleton", "solomillo", "buey", "cachopo",
    "carrilleras", "rabo-de-toro", "pulpo", "bacalao", "merluza",
    "fabada", "cocido", "albondigas", "croquetas", "tortilla",
    "salmón", "lenguado", "lubina", "dorada", "rodaballo",
    "sardinas", "sardinillas", "marmitako", "marmitaco",
    ]
MAX_NUEVAS_POR_LOTE = 250
MAX_SUBMAPS_POR_SITIO = 12
PAUSA_SEG = 0.45

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept-Language": "es-ES,es;q=0.9",
}

SINONIMOS_ALIAS = {
    "entrecot": ["entrecot", "entrecote", "lomo bajo", "filete de ternera", "carne a la plancha"],
    "entrecote": ["entrecot", "entrecote", "lomo bajo", "filete de ternera"],
    "chuleton": ["chuleton", "chuleta de vaca", "chuleta de buey", "carne a la brasa"],
    "buey": ["buey", "vaca vieja", "vacuno mayor"],
    "solomillo": ["solomillo", "medallones", "turnedo"],
    "ternera": ["ternera", "vacuno", "res"],
    "patata": ["patata", "papa"],
    "papa": ["papa", "patata"],
    "judia": ["judia", "alubia", "habichuela", "frijol"],
    "alubia": ["alubia", "judia", "fabe", "frijol"],
    "guisante": ["guisante", "chicharo", "arveja"],
    "calabacin": ["calabacin", "zucchini"],
    "bonito": ["bonito", "atun"],
    "atun": ["atun", "bonito"],
    "yogur": ["yogur", "yogurt"],
    "gamba": ["gamba", "langostino", "camaron"],
    "langostino": ["langostino", "gamba", "camaron"],
}

STOPWORDS = {
    "de", "del", "la", "el", "los", "las", "en", "con", "sin", "y", "o",
    "a", "al", "para", "por", "un", "una", "unos", "unas", "receta",
    "como", "hacer", "facil", "rapida", "rapido", "casera", "casero",
    "tradicional", "mejor", "paso", "estilo",
}


def norm(texto: str) -> str:
    base = unicodedata.normalize("NFD", (texto or "").lower().strip())
    return "".join(c for c in base if unicodedata.category(c) != "Mn")


def norm_url(url: str) -> str:
    return (url or "").strip().split("#")[0].split("?")[0].rstrip("/").lower()


def tokens_utiles(texto: str) -> list[str]:
    palabras = re.findall(r"[a-z0-9]+", norm(texto))
    return [p for p in palabras if len(p) >= 3 and p not in STOPWORDS and not p.isdigit()]


def generar_alias_busqueda(receta: dict) -> list[str]:
    alias = []
    vistos = set()

    def agregar(frase: str):
        limpia = re.sub(r"\s+", " ", (frase or "").strip().lower())
        clave = norm(limpia)
        if not clave or len(clave) < 3 or clave in vistos:
            return
        vistos.add(clave)
        alias.append(limpia)

    titulo = receta.get("titulo", "")
    titulo_sin_prefijo = re.sub(r"^\s*receta\s+de\s+", "", titulo, flags=re.I).strip()
    if norm(titulo_sin_prefijo) != norm(titulo):
        agregar(titulo_sin_prefijo)

    tit_tokens = tokens_utiles(titulo_sin_prefijo)
    if len(tit_tokens) >= 2:
        agregar(" ".join(tit_tokens[:2]))
    if len(tit_tokens) >= 3:
        agregar(" ".join(tit_tokens[:3]))

    for tok in tit_tokens[:4]:
        agregar(tok)
        for sin in SINONIMOS_ALIAS.get(tok, []):
            agregar(sin)

    for ing in (receta.get("ingredientes") or [])[:3]:
        pb = (ing.get("producto_busqueda") or "").strip()
        ing_tokens = tokens_utiles(pb)
        if ing_tokens:
            for sin in SINONIMOS_ALIAS.get(ing_tokens[0], []):
                agregar(sin)

    return alias[:12]


def descargar(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = resp.read()
    if url.endswith(".gz") or data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return data.decode("utf-8", errors="ignore")


def extraer_locs(xml_texto: str) -> list[str]:
    return [html.unescape(u.strip()) for u in re.findall(r"<loc>(.*?)</loc>", xml_texto, re.S)]


def limpiar_producto_busqueda(ing: str) -> str:
    txt = re.sub(
        r"^\s*[\d.,/¼½¾]+\s*(g|gr|gramos?|kg|ml|l|litros?|cc|cucharadas?|cucharaditas?|soperas?|tazas?|vasos?|unidades?|ud|dientes?|pizcas?|lonchas?|filetes?|rodajas?|ramitas?|hojas?)?\s*(de\s+)?",
        "",
        ing,
        flags=re.I,
    )
    txt = re.sub(r"\(.*?\)", "", txt)
    txt = re.split(r"[,;]", txt)[0].strip()
    return txt or ing.strip()


def buscar_recipe_ldjson(html_texto: str) -> dict | None:
    for bloque in re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html_texto,
        re.S | re.I,
    ):
        try:
            data = json.loads(bloque.strip())
        except Exception:
            continue
        pila = data if isinstance(data, list) else [data]
        while pila:
            actual = pila.pop(0)
            if not isinstance(actual, dict):
                continue
            if "@graph" in actual and isinstance(actual["@graph"], list):
                pila.extend(actual["@graph"])
            tipo = actual.get("@type", "")
            es_receta = tipo == "Recipe" or (isinstance(tipo, list) and "Recipe" in tipo)
            if es_receta and actual.get("name") and actual.get("recipeIngredient"):
                return actual
    return None


def convertir_receta(ld: dict, url: str) -> dict:
    cat = ld.get("recipeCategory", "Receta")
    if isinstance(cat, list):
        cat = cat[0] if cat else "Receta"
    rac = ld.get("recipeYield", "-")
    if isinstance(rac, list):
        rac = rac[0] if rac else "-"

    pasos = []
    for p in ld.get("recipeInstructions", []):
        if isinstance(p, str) and p.strip():
            pasos.append(html.unescape(p.strip()))
        elif isinstance(p, dict):
            if p.get("text"):
                pasos.append(html.unescape(str(p["text"]).strip()))
            elif isinstance(p.get("itemListElement"), list):
                for sub in p["itemListElement"]:
                    if isinstance(sub, dict) and sub.get("text"):
                        pasos.append(html.unescape(str(sub["text"]).strip()))

    ingredientes = []
    for ing in ld.get("recipeIngredient", []):
        orig = html.unescape(str(ing).strip())
        if orig:
            ingredientes.append({
                "original": orig,
                "producto_busqueda": limpiar_producto_busqueda(orig),
            })

    receta = {
        "titulo": html.unescape(str(ld["name"]).strip()),
        "categoria": html.unescape(str(cat).strip()),
        "raciones": rac,
        "url": url,
        "ingredientes": ingredientes,
        "pasos": pasos,
    }
    receta["alias_busqueda"] = generar_alias_busqueda(receta)
    return receta


def main():
    if not RUTA_JSON.exists():
        raise FileNotFoundError(f"No se encontró {RUTA_JSON}")

    if not RESPALDO.exists():
        shutil.copy2(RUTA_JSON, RESPALDO)
        print(f"Respaldo inicial guardado en: {RESPALDO}")

    recetas = json.loads(RUTA_JSON.read_text(encoding="utf-8"))
    titulos_vistos = {norm(r.get("titulo", "")) for r in recetas}
    urls_vistas = {norm_url(r.get("url", "")) for r in recetas if r.get("url")}
    print(f"Recetas existentes cargadas: {len(recetas)}")

    filtros_norm = [norm(p) for p in PALABRAS_LOTE if p.strip()]
    candidatas = []

    for indice in SITEMAPS_INDICE:
        try:
            locs = extraer_locs(descargar(indice))
        except Exception as e:
            print(f"Aviso: no se pudo leer {indice} ({e})")
            continue

        submaps = [u for u in locs if ".xml" in u.lower()]
        if submaps:
            for sm in submaps[:MAX_SUBMAPS_POR_SITIO]:
                try:
                    candidatas.extend(extraer_locs(descargar(sm)))
                except Exception:
                    continue
        else:
            candidatas.extend(locs)

    urls_filtradas = []
    vistas_en_lote = set()
    for u in candidatas:
        u_n = norm_url(u)
        if not u_n or u_n in urls_vistas or u_n in vistas_en_lote:
            continue
        if filtros_norm and not any(f in u_n for f in filtros_norm):
            continue
        vistas_en_lote.add(u_n)
        urls_filtradas.append(u)

    print(f"URLs candidatas nuevas para este lote: {len(urls_filtradas)}")
    anadidas = 0

    for u in urls_filtradas:
        if anadidas >= MAX_NUEVAS_POR_LOTE:
            break
        try:
            ld = buscar_recipe_ldjson(descargar(u))
            if not ld:
                continue
            nueva = convertir_receta(ld, u)
            t_n = norm(nueva["titulo"])
            if not t_n or t_n in titulos_vistos:
                continue
            recetas.append(nueva)
            titulos_vistos.add(t_n)
            urls_vistas.add(norm_url(u))
            anadidas += 1
            print(f"+ [{anadidas}] {nueva['titulo']}")
            time.sleep(PAUSA_SEG)
        except Exception:
            continue

    for rec in recetas:
        rec["alias_busqueda"] = generar_alias_busqueda(rec)

    RUTA_JSON.write_text(json.dumps(recetas, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Añadidas en este lote: {anadidas} | Total final en {RUTA_JSON}: {len(recetas)}")


if __name__ == "__main__":
    main()
