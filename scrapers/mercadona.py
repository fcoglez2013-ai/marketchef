import requests
import json
import os
import time

def extraer_todo_mercadona():
    dominio = "https://" + "tienda.mercadona.es"
    url_indice = dominio + "/api/categories/"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "es-ES,es;q=0.9"
    }

    excluir = [
        "cuidado del cabello", "cuidado facial y corporal", "fitoterapia",
        "limpieza y hogar", "maquillaje", "mascotas", "bebé"
    ]

    print("Obteniendo índice de categorías de Mercadona...")
    resp_indice = requests.get(url_indice, headers=headers)
    
    if resp_indice.status_code != 200:
        print(f"Error al obtener el índice: Código {resp_indice.status_code}")
        return

    categorias_principales = resp_indice.json().get("results", [])
    subcategorias_comida = []

    for cat in categorias_principales:
        nombre_cat = cat.get("name", "").lower()
        if any(palabra in nombre_cat for palabra in excluir):
            continue
            
        for sub in cat.get("categories", []):
            subcategorias_comida.append({
                "id": sub.get("id"),
                "nombre_seccion": cat.get("name"),
                "nombre_sub": sub.get("name")
            })

    print(f"Se han detectado {len(subcategorias_comida)} secciones de alimentación. Descargando productos...")

    productos_limpios = []
    ids_vistos = set()

    for indice, sub in enumerate(subcategorias_comida, start=1):
        url_sub = f"{dominio}/api/categories/{sub['id']}/"
        resp_sub = requests.get(url_sub, headers=headers)
        
        if resp_sub.status_code == 200:
            datos_sub = resp_sub.json()
            for grupo in datos_sub.get("categories", []):
                for item in grupo.get("products", []):
                    prod_id = item.get("id")
                    if prod_id in ids_vistos:
                        continue
                    ids_vistos.add(prod_id)

                    info_precio = item.get("price_instructions", {})
                    nombre = item.get("display_name")
                    precio = info_precio.get("unit_price")
                    precio_anterior = info_precio.get("previous_unit_price")
                    precio_bulk = info_precio.get("bulk_price")
                    unidad_ref = info_precio.get("reference_format")
                    imagen = item.get("thumbnail", "")

                    precio_f = float(precio) if precio else 0.0
                    antes_f = float(precio_anterior) if precio_anterior else None
                    etiqueta = None
                    if antes_f and antes_f > precio_f:
                        dto = round((1 - (precio_f / antes_f)) * 100)
                        etiqueta = f"-{dto}%" if dto > 0 else "Oferta"

                    productos_limpios.append({
                        "supermercado": "Mercadona",
                        "seccion": sub["nombre_seccion"],
                        "categoria": sub["nombre_sub"],
                        "producto": nombre,
                        "precio": precio_f,
                        "precio_unidad": float(precio_bulk) if precio_bulk else None,
                        "unidad_medida": unidad_ref,
                        "en_oferta": antes_f is not None,
                        "precio_antes": antes_f,
                        "etiqueta_oferta": etiqueta,
                        "imagen": imagen
                    })
            print(f"[{indice}/{len(subcategorias_comida)}] Descargado: {sub['nombre_seccion']} > {sub['nombre_sub']}")
        else:
            print(f"[{indice}/{len(subcategorias_comida)}] Omitido ({resp_sub.status_code}): {sub['nombre_sub']}")

        time.sleep(0.2)

    carpeta_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_salida = os.path.join(carpeta_actual, "..", "web", "datos.json")
    
    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(productos_limpios, f, ensure_ascii=False, indent=4)

    print(f"\n¡Completado! Se han guardado {len(productos_limpios)} productos de alimentación en web/datos.json")

if __name__ == "__main__":
    extraer_todo_mercadona()
