import json
import os
import re

# 1. Mapa para unificar categorías parecidas en filtros limpios
MAPA_CATEGORIAS = {
    "Pescado": "Pescados y mariscos",
    "Mariscos": "Pescados y mariscos",
    "Pescados y mariscos": "Pescados y mariscos",
    "Aperitivos": "Aperitivos y tapas",
    "Aperitivos y tapas": "Aperitivos y tapas",
    "Huevos": "Huevos y lácteos",
    "Huevos y lácteos": "Huevos y lácteos",
    "Postres": "Postres y repostería",
    "Postres fáciles y rápidos": "Postres y repostería",
    "Pollo": "Carnes y aves",
    "Carne": "Carnes y aves",
    "Vegetarianas": "Verduras y vegetariano",
    "Ensaladas": "Ensaladas",
    "Arroces y cereales": "Arroces y cereales",
    "Pasta": "Pasta",
    "Sopas y cremas": "Sopas y cremas",
    "Recetas con Thermomix": "Thermomix",
    "Recetas de Navidad": "Especial Navidad",
    "Horno": "Al horno",
}


# 2. Unidades y palabras de relleno a eliminar para aislar el producto de supermercado
UNIDADES = [
    "gramos", "gramo", "grs", "gr", "g",
    "kilogramos", "kilogramo", "kilos", "kilo", "kgs", "kg",
    "mililitros", "mililitro", "mls", "ml",
    "litros", "litro", "lts", "lt", "l",
    "cucharadas", "cucharada", "cdas", "cda",
    "cucharaditas", "cucharadita", "cdtas", "cdta",
    "tazas", "taza", "vasos", "vaso",
    "dientes", "diente", "ramitas", "ramita", "ramas", "rama",
    "hojas", "hoja", "rebanadas", "rebanada", "rodajas", "rodaja",
    "lonchas", "loncha", "latas", "lata", "botes", "bote",
    "paquetes", "paquete", "sobres", "sobre", "pizca", "pizcas",
    "chorrito", "chorro", "puñado", "puñados", "unidades", "unidad",
    "trozos", "trozo", "filetes", "filete", "pechugas", "pechuga",
    "muslos", "muslo", "cabezas", "cabeza", "manojos", "manojo",
]

ADJETIVOS_PREPARACION = [
    "picada", "picado", "picadas", "picados",
    "rallado", "rallada", "rallados", "ralladas",
    "troceado", "troceada", "troceados", "troceadas",
    "cortado", "cortada", "cortados", "cortadas",
    "fileteado", "fileteada", "fileteados", "fileteadas",
    "pelado", "pelada", "pelados", "peladas",
    "fresco", "fresca", "frescos", "frescas",
    "cocido", "cocida", "cocidos", "cocidas",
    "molido", "molida", "molidos", "molidas",
    "triturado", "triturada", "batido", "batida",
    "en polvo", "al gusto", "opcional", "para decorar",
    "para freír", "maduro", "madura", "maduros", "maduras",
    "grande", "grandes", "mediano", "mediana", "medianos", "medianas",
    "pequeño", "pequeña", "pequeños", "pequeñas",
    "bien frío", "bien fría", "a temperatura ambiente",
]

def limpiar_ingrediente(texto_original):
    """Convierte '200 g de pechuga de pollo fileteada' en 'pechuga de pollo'."""
    texto = texto_original.lower().strip()

    # Quitar contenido entre paréntesis: ej. "harina (de trigo)" -> "harina"
    texto = re.sub(r"\([^)]*\)", "", texto)

    # Quitar todo lo que vaya después de una coma o dos puntos: ej. "cebolla, picada fina"
    texto = texto.split(",")[0].split(":")[0]

    # Quitar números, fracciones y símbolos de cantidad al principio (ej. "1/2", "200", "1,5")
    texto = re.sub(r"^[\d\s/.,½¼¾⅓⅔-]+", "", texto).strip()

    # Quitar unidad de medida al inicio seguida opcionalmente de "de "
    patron_unidades = r"^(?:" + "|".join(UNIDADES) + r")\b\s*(?:de\s+)?"
    texto = re.sub(patron_unidades, "", texto).strip()

    # Quitar preposición "de " suelta al principio si quedó
    texto = re.sub(r"^de\s+", "", texto).strip()

    # Quitar adjetivos de preparación (picado, rallado, al gusto, etc.)
    for adj in ADJETIVOS_PREPARACION:
        texto = re.sub(r"\b" + re.escape(adj) + r"\b", "", texto)

    # Limpiar espacios dobles o signos sueltos
    texto = re.sub(r"\s+", " ", texto).strip(" .;-")

    # Si tras limpiar quedó vacío, devolver el original en minúsculas
    return texto if len(texto) >= 2 else texto_original.lower().strip()

def procesar_recetas():
    ruta_entrada = os.path.join("web", "recetas_cocina.json")
    ruta_salida = os.path.join("web", "recetas_cocina.json")

    if not os.path.exists(ruta_entrada):
        print(f"[!] No se encontró el archivo {ruta_entrada}")
        return

    with open(ruta_entrada, "r", encoding="utf-8") as f:
        recetas = json.load(f)

    categorias_finales = set()

    for receta in recetas:
        # 1. Unificar categoría
        cat_original = receta.get("categoria", "Otros")
        cat_unificada = MAPA_CATEGORIAS.get(cat_original, cat_original)
        receta["categoria"] = cat_unificada
        categorias_finales.add(cat_unificada)

        # 2. Normalizar ingredientes manteniendo el original y el buscable
        ingredientes_raw = receta.get("ingredientes", [])
        ingredientes_procesados = []

        for ing in ingredientes_raw:
            # Evitar reprocesar si ya es un diccionario
            texto_orig = ing["original"] if isinstance(ing, dict) else ing
            busqueda = limpiar_ingrediente(texto_orig)
            ingredientes_procesados.append({
                "original": texto_orig,
                "producto_busqueda": busqueda
            })

        receta["ingredientes"] = ingredientes_procesados

    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(recetas, f, ensure_ascii=False, indent=2)

    print(f"Proceso completado sobre {len(recetas)} recetas.")
    print(f"Categorías unificadas ({len(categorias_finales)}): {sorted(list(categorias_finales))}")
    if recetas:
        print("\nEjemplo de ingredientes normalizados en la primera receta:")
        for item in recetas[0]["ingredientes"][:5]:
            print(f"  - Original: '{item['original']}'  --->  Búsqueda súper: '{item['producto_busqueda']}'")

if __name__ == "__main__":
    procesar_recetas()
