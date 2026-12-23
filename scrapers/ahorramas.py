from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import time
from playwright.sync_api import sync_playwright


def extraer_ahorramas():
    dominio = "https://www.ahorramas.com/"

    secciones = [
        {"nombre": "CarnicerÃ­a", "ruta": "frescos/carniceria/"},
        {"nombre": "CharcuterÃ­a", "ruta": "frescos/charcuteria/"},
        {"nombre": "PescaderÃ­a", "ruta": "frescos/pescado-y-mariscos/"},
        {"nombre": "Frutas", "ruta": "frescos/frutas/"},
        {"nombre": "Verduras", "ruta": "frescos/verduras-y-hortalizas/"},
        {"nombre": "Quesos", "ruta": "frescos/quesos/"},
        {"nombre": "Huevos", "ruta": "frescos/huevos/"},
        {"nombre": "Lácteos", "ruta": "lacteos/"},
        {"nombre": "Aceite, Vinagre y Sal", "ruta": "alimentacion/aceite-vinagre-y-sal/"},
        {"nombre": "Despensa", "ruta": "alimentacion/"},
        {"nombre": "Bebidas", "ruta": "bebidas/"},
        {"nombre": "Congelados", "ruta": "congelados/"},
        {"nombre": "Limpieza", "ruta": "limpieza/"},
        {"nombre": "Cuidado Personal", "ruta": "cuidado-personal/"},
        {"nombre": "Hogar", "ruta": "hogar/"},
        {"nombre": "Bebé", "ruta": "bebe/"},
        {"nombre": "Mascotas", "ruta": "mascotas/"}
    ]

    productos_ahorramas = []
    nombres_vistos = set()
    tamano_pagina = 60

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled", "--no-sandbox"]
        )
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
            locale="es-ES",
            viewport={"width": 1366, "height": 900}
        )
        context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        page = context.new_page()

        print("Conectando con Ahorramas mediante navegador...")
        try:
            page.goto(dominio, wait_until="networkidle", timeout=45000)
            page.wait_for_timeout(2000)
            for sel_cookie in ["#onetrust-accept-btn-handler", "button:has-text('Aceptar todas')", "button:has-text('Aceptar')"]:
                btn_c = page.locator(sel_cookie).first
                if btn_c.is_visible(timeout=1500):
                    btn_c.click()
                    page.wait_for_timeout(1000)
                    break
            for sel_close in [".modal .close", "button[aria-label='Close']", ".btn-close"]:
                btn_x = page.locator(sel_close).first
                if btn_x.is_visible(timeout=1000):
                    btn_x.click()
                    page.wait_for_timeout(800)
        except Exception as e:
            print(f"Error al conectar con la portada de Ahorramas: {e}")
            browser.close()
            return []

        for sec in secciones:
            url_base_sec = urljoin(dominio, sec["ruta"])
            start = 0
            contador_sec = 0
            print(f"\nIniciando descarga de: {sec['nombre']}")

            while True:
                url = f"{url_base_sec}?start={start}&sz={tamano_pagina}"
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=35000)
                    try:
                        page.wait_for_selector(".product-tile, [data-pid]", timeout=10000)
                    except Exception:
                        pass

                    page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
                    page.wait_for_timeout(800)
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    page.wait_for_timeout(1200)

                    html = page.content()
                    soup = BeautifulSoup(html, "html.parser")
                    tarjetas = soup.select(".product-tile, [data-pid].product")

                    if not tarjetas:
                        if start == 0:
                            titulo_pag = soup.title.string.strip() if soup.title and soup.title.string else "Sin tÃ­tulo"
                            print(f"  [Aviso] Sin tarjetas en {url} (TÃ­tulo pÃ¡gina: {titulo_pag})")
                        break

                    nuevos_en_pagina = 0
                    for tarjeta in tarjetas:
                        nombre_el = tarjeta.select_one(".pdp-link a, .link, .product-name a, .product-name")
                        precio_el = tarjeta.select_one(".sales .value, .price .value, [itemprop='price']")

                        if not nombre_el:
                            continue

                        nombre = nombre_el.get_text(" ", strip=True)
                        if not nombre or nombre in nombres_vistos:
                            continue

                        precio_num = 0.0
                        if precio_el:
                            raw_content = precio_el.get("content")
                            if raw_content:
                                try:
                                    precio_num = float(str(raw_content).replace(",", "."))
                                except ValueError:
                                    precio_num = 0.0
                            if precio_num <= 0:
                                match_precio = re.search(r"(\d+[.,]\d+)", precio_el.get_text(strip=True))
                                if match_precio:
                                    precio_num = float(match_precio.group(1).replace(",", "."))

                        if precio_num <= 0:
                            continue

                        nombres_vistos.add(nombre)

                        precio_antes = None
                        en_oferta = False
                        etiqueta_oferta = None
                        antes_el = tarjeta.select_one(".strike-through .value, .original-price .value, del .value, .list .value")
                        if antes_el:
                            match_antes = re.search(r"(\d+[.,]\d+)", antes_el.get_text(strip=True))
                            if match_antes:
                                val_antes = float(match_antes.group(1).replace(",", "."))
                                if val_antes > precio_num:
                                    precio_antes = val_antes
                                    en_oferta = True
                                    dto = round((1 - (precio_num / precio_antes)) * 100)
                                    etiqueta_oferta = f"-{dto}%" if dto > 0 else "Oferta"

                        precio_unidad = None
                        unidad_medida = None
                        unit_el = tarjeta.select_one(".unit-price, .price-per-unit, .product-unit-price, .pum")
                        texto_busqueda_unit = unit_el.get_text(" ", strip=True) if unit_el else tarjeta.get_text(" ", strip=True)
                        match_unit = re.search(r"(\d+[.,]\d+)\s*â‚¬?\s*/\s*(kg|kilo|l|litro|ud|unidad|100\s*g|100\s*ml)", texto_busqueda_unit, re.IGNORECASE)
                        if match_unit:
                            precio_unidad = float(match_unit.group(1).replace(",", "."))
                            raw_u = match_unit.group(2).lower().replace(" ", "")
                            if raw_u in ("kg", "kilo"):
                                unidad_medida = "kg"
                            elif raw_u in ("l", "litro"):
                                unidad_medida = "L"
                            elif raw_u in ("ud", "unidad"):
                                unidad_medida = "ud"
                            else:
                                unidad_medida = raw_u

                        imagen = ""
                        for img in tarjeta.select("img"):
                            src = img.get("data-src") or img.get("src") or ""
                            if not src or ".svg" in src.lower() or "attributes" in src.lower():
                                continue
                            imagen = urljoin(dominio, src)
                            break

                        productos_ahorramas.append({
                            "supermercado": "Ahorramas",
                            "seccion": sec["nombre"],
                            "categoria": sec["nombre"],
                            "producto": nombre,
                            "precio": precio_num,
                            "precio_unidad": precio_unidad,
                            "unidad_medida": unidad_medida,
                            "en_oferta": en_oferta,
                            "precio_antes": precio_antes,
                            "etiqueta_oferta": etiqueta_oferta,
                            "imagen": imagen
                        })
                        contador_sec += 1
                        nuevos_en_pagina += 1

                    print(f"  -> Lote start={start}: +{nuevos_en_pagina} productos nuevos")

                    if nuevos_en_pagina == 0:
                        break

                    start += tamano_pagina
                    time.sleep(1)

                except Exception as e:
                    print(f"Error en {sec['nombre']} (start={start}): {e}")
                    break

            print(f"Total descargado de Ahorramas > {sec['nombre']}: {contador_sec} productos")

        browser.close()

    return productos_ahorramas


if __name__ == "__main__":
    lista = extraer_ahorramas()
    print(f"\nTotal extraÃ­do de Ahorramas: {len(lista)} productos.")
    for item in lista[:3]:
        print(item)

