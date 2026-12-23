import time
from urllib.parse import urljoin
from curl_cffi import requests

DOMINIO = "https://www." + "dia" + ".es/"
API_PLP = DOMINIO + "api/v1/plp-back/reduced/catalogo"

HEADERS = {
    "Accept": "application/json",
    "Referer": DOMINIO,
}

def _seccion_desde_url(url_prod):
    u = (url_prod or "").lower()
    if any(k in u for k in ("/charcuteria", "/quesos")):
        return "Charcutería y Quesos"
    if any(k in u for k in ("/carnes", "/pollo", "/vacuno", "/cerdo")):
        return "Carnicería"
    if any(k in u for k in ("/pescados", "/mariscos", "/ahumados")):
        return "Pescadería"
    if any(k in u for k in ("/frutas", "/verduras")):
        return "Frutas y Verduras"
    if any(k in u for k in ("/leche", "/huevos", "/mantequilla", "/yogures", "/postres")):
        return "Lácteos y Huevos"
    if any(k in u for k in ("/panaderia", "/galletas", "/bollos", "/cereales", "/cafes", "/cacaos", "/dulces")):
        return "Panadería y Dulces"
    if any(k in u for k in ("/pizzas", "/refrigerados", "/platos-preparados")):
        return "Platos Preparados"
    if "/congelados" in u:
        return "Congelados"
    if any(k in u for k in ("/cervezas", "/vinos", "/bebidas-con-alcohol")):
        return "Bodega"
    if any(k in u for k in ("/agua", "/refrescos", "/zumos")):
        return "Bebidas"
    if "/limpieza" in u:
        return "Limpieza y Hogar"
    if any(k in u for k in ("/perfumeria", "/higiene", "/salud")):
        return "Cuidado Personal"
    if "/bebe" in u:
        return "Bebé"
    if "/mascotas" in u:
        return "Mascotas"
    return "Despensa"

def extraer_dia(max_paginas=350):
    sesion = requests.Session(impersonate="chrome")
    sesion.headers.update(HEADERS)

    print("Conectando con catálogo JSON de Dia...")
    try:
        sesion.get(DOMINIO, timeout=15)
    except Exception as e:
        print(f"Error al conectar con Dia: {e}")
        return []

    productos_dia = []
    vistos = set()
    pagina = 1
    total_paginas = 1

    while pagina <= total_paginas and pagina <= max_paginas:
        try:
            r = sesion.get(
                API_PLP,
                params={"navigation": "catalogo", "page": pagina},
                timeout=15,
            )
            data = r.json()
            items = data.get("plp_items") or []
            if not items:
                break

            pag_info = data.get("pagination") or {}
            total_paginas = int(pag_info.get("total_pages") or 1)

            for item in items:
                sku = str(item.get("sku_id") or item.get("object_id") or "")
                nombre = (item.get("display_name") or "").strip()
                if not nombre:
                    continue
                clave = sku or nombre.lower()
                if clave in vistos:
                    continue
                vistos.add(clave)

                precios = item.get("prices") or {}
                precio = precios.get("price")
                if precio is None:
                    continue
                precio = float(precio)

                p_tachado = precios.get("strikethrough_price")
                dto = precios.get("discount_percentage") or 0
                en_oferta = bool(precios.get("is_promo_price") or precios.get("is_club_price") or (p_tachado and float(p_tachado) > precio))
                precio_antes = float(p_tachado) if (p_tachado and float(p_tachado) > precio) else None
                etiq = f"-{int(dto)}%" if dto else ("Oferta CLUB" if precios.get("is_club_price") else ("Oferta" if en_oferta else ""))

                p_unidad = precios.get("price_per_unit")
                p_unidad = float(p_unidad) if p_unidad is not None else None
                raw_u = (precios.get("measure_unit") or "").lower()
                u_medida = "kg" if "kilo" in raw_u else ("L" if "litro" in raw_u else ("ud" if raw_u else ""))

                img_rel = item.get("image") or ""
                imagen = urljoin(DOMINIO, img_rel) if img_rel else ""
                seccion = _seccion_desde_url(item.get("url") or "")

                productos_dia.append({
                    "supermercado": "Dia",
                    "seccion": seccion,
                    "categoria": seccion,
                    "producto": nombre,
                    "precio": precio,
                    "precio_unidad": p_unidad,
                    "unidad_medida": u_medida,
                    "en_oferta": en_oferta,
                    "precio_antes": precio_antes,
                    "etiqueta_oferta": etiq,
                    "imagen": imagen,
                })

            if pagina % 25 == 0 or pagina == 1:
                print(f"  -> Dia página {pagina}/{min(total_paginas, max_paginas)}: {len(productos_dia)} productos acumulados...")

            pagina += 1
            time.sleep(0.12)
        except Exception as e:
            print(f"  Aviso en página {pagina} de Dia: {e}")
            break

    return productos_dia

if __name__ == "__main__":
    lista = extraer_dia()
    print(f"\nTotal extraído de Dia: {len(lista)} productos.")
