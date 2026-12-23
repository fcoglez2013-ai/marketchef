import re
import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from curl_cffi import requests

DOMINIO = "https://www." + "elcorteingles" + ".es"
HEADERS = {
    "Referer": DOMINIO + "/supermercado/",
}

SECCIONES_RAIZ = [
    "/supermercado/frescos/",
    "/supermercado/alimentacion-general/",
    "/supermercado/desayuno-dulces-y-pan/",
    "/supermercado/lacteos/",
    "/supermercado/congelados/",
    "/supermercado/bebidas/",
    "/supermercado/bodega/",
    "/supermercado/drogueria-y-limpieza/",
    "/supermercado/cuidado-personal-y-belleza/",
    "/supermercado/bebes/",
    "/supermercado/mascotas/",
    "/supermercado/nutricion-y-bienestar/",
]

def _precio(txt):
    if not txt:
        return None
    limpio = txt.replace(".", "").replace(",", ".", 1) if txt.count(",") == 1 and "." in txt else txt
    m = re.search(r"(\d+[.,]\d{2})", limpio)
    return float(m.group(1).replace(",", ".")) if m else None

def _es_ruta_valida(href):
    if not href.startswith("/supermercado/"):
        return False
    excluir = ("/B00", "/p/", "/marcas/", "buscar", "ofertas-flash", "folletos", "club-del-gourmet", "tarjeta", "ayuda")
    if any(x in href for x in excluir):
        return False
    ruta = urlparse(href).path
    if not ruta.endswith("/"):
        ruta += "/"
    partes = [p for p in ruta.split("/") if p]
    return 2 <= len(partes) <= 5 and not partes[-1].isdigit()

def _descubrir_subcategorias():
    rutas = []
    vistas = set()

    for sec in SECCIONES_RAIZ:
        try:
            r = requests.get(DOMINIO + sec, headers=HEADERS, impersonate="chrome", timeout=25)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            encontradas_sec = 0
            for a in soup.find_all("a", href=True):
                href = a["href"]
                if not _es_ruta_valida(href):
                    continue
                ruta = urlparse(href).path
                if not ruta.endswith("/"):
                    ruta += "/"
                # Nos quedamos con subcategorías que cuelgan de esta sección
                if ruta.startswith(sec) and ruta != sec and ruta not in vistas:
                    vistas.add(ruta)
                    rutas.append(ruta)
                    encontradas_sec += 1
            # Si una sección no expone subcategorías en el HTML, añadimos la propia sección
            if encontradas_sec == 0 and sec not in vistas:
                vistas.add(sec)
                rutas.append(sec)
            time.sleep(0.15)
        except Exception as e:
            print(f"  Aviso explorando {sec}: {e}")

    for extra in (
        "/supermercado/frescos/carniceria/",
        "/supermercado/frescos/carniceria/vacuno/",
        "/supermercado/frescos/carniceria/vacuno/vaca/",
        "/supermercado/frescos/carniceria/vacuno/anojo/",
        "/supermercado/frescos/carniceria/vacuno/ternera/",
        "/supermercado/frescos/carniceria/vacuno/buey/",
    ):
        if extra not in vistas:
            vistas.add(extra)
            rutas.insert(0, extra)

    return rutas[:140]

def extraer_elcorteingles(paginas_por_ruta=8):
    lista = []
    vistos = set()
    rutas = _descubrir_subcategorias()
    print(f"  Subcategorías detectadas en El Corte Inglés: {len(rutas)}")

    for ruta in rutas:
        nuevos_ruta = 0
        for pagina in range(1, paginas_por_ruta + 1):
            url = DOMINIO + ruta if pagina == 1 else f"{DOMINIO}{ruta}{pagina}/"
            try:
                r = requests.get(url, headers=HEADERS, impersonate="chrome", timeout=25)
                if r.status_code != 200:
                    break

                soup = BeautifulSoup(r.text, "html.parser")
                cards = soup.select(".food-product-preview-responsive")
                if not cards:
                    break

                nuevos_pag = 0
                for card in cards:
                    img_el = card.select_one(".food-product-preview-responsive__image img")
                    link_el = card.select_one("a.food-product-preview-responsive__link")
                    nombre = ""
                    if img_el and img_el.get("alt"):
                        nombre = img_el["alt"].strip()
                    elif link_el:
                        nombre = link_el.get_text(" ", strip=True)

                    if not nombre:
                        continue

                    p_el = card.select_one(".food-prices__price")
                    precio = _precio(p_el.get_text(strip=True) if p_el else "")
                    if not precio:
                        continue

                    clave = f"{nombre.lower()}_{precio}"
                    if clave in vistos:
                        continue
                    vistos.add(clave)

                    ant_el = card.select_one(".food-prices__previous-price, .food-prices__old-price")
                    p_antes = _precio(ant_el.get_text(strip=True) if ant_el else "")
                    badge_el = card.select_one(".product-badges")
                    etiq = badge_el.get_text(" ", strip=True) if badge_el else ""
                    en_oferta = bool(p_antes and p_antes > precio) or bool(etiq)

                    u_el = card.select_one(".food-prices__measurement-unit")
                    u_txt = u_el.get_text(" ", strip=True) if u_el else ""
                    m_u = re.search(r"(\d+[.,]\d{2})\s*€\s*/\s*([a-zA-Z0-9]+)", u_txt)
                    p_unidad = float(m_u.group(1).replace(",", ".")) if m_u else None
                    u_medida = m_u.group(2).lower() if m_u else ""

                    img = ""
                    if img_el:
                        img = img_el.get("src") or img_el.get("data-src") or ""
                        if img.startswith("//"):
                            img = "https:" + img
                        elif img.startswith("/"):
                            img = urljoin(DOMINIO, img)

                    lista.append({
                        "supermercado": "El Corte Inglés",
                        "seccion": ruta,
                        "categoria": ruta,
                        "producto": nombre,
                        "precio": precio,
                        "precio_unidad": p_unidad,
                        "unidad_medida": u_medida,
                        "en_oferta": en_oferta,
                        "precio_antes": p_antes,
                        "etiqueta_oferta": etiq,
                        "imagen": img,
                    })
                    nuevos_ruta += 1
                    nuevos_pag += 1

                if nuevos_pag == 0:
                    break
                time.sleep(0.2)
            except Exception as e:
                print(f"  Aviso en {url}: {e}")
                break

        if nuevos_ruta > 0:
            print(f"  -> {ruta}: +{nuevos_ruta} productos")

    return lista

if __name__ == "__main__":
    res = extraer_elcorteingles()
    print(f"\nTotal extraído de El Corte Inglés: {len(res)} productos.")
