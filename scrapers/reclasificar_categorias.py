import json
import re
import shutil
from collections import Counter

ARCHIVO_JSON = "web/recetas_cocina_limpias.json"
ARCHIVO_BACKUP = "web/recetas_cocina_limpias.bak.json"

REGLAS_CATEGORIAS = [
    ("Postres y frutas", [
        "postre", "dulce", "tarta", "bizcocho", "flan", "galleta", "helado",
        "natillas", "torrija", "brownie", "magdalena", "muffin", "pancake",
        "tortita", "compota", "macedonia", "chocolate", "turrón", "turron",
        "polvorón", "polvoron", "mantecado", "roscón", "roscon", "pastel",
        "pavlova", "crema pastelera", "arroz con leche", "fruta", "manzana asada",
        "plátano", "fresas con", "mousse", "tiramisú", "tiramisu", "cheesecake"
    ]),
    ("Arroces y pasta", [
        "arroz", "paella", "risotto", "fideuá", "fideua", "pasta", "macarrones",
        "espaguetis", "spaghetti", "lasaña", "lasana", "canelones", "tallarines",
        "ravioli", "ñoquis", "gnocchi", "noodles", "ramen", "tagliatelle", "penne"
    ]),
    ("Pescados y mariscos", [
        "pescado", "marisco", "marmitako", "marmitaco", "merluza", "bacalao",
        "sardina", "sardinilla", "pulpo", "salmón", "salmon", "atún", "atun",
        "bonito", "lubina", "dorada", "rape", "rodaballo", "lenguado", "besugo",
        "boquerón", "boqueron", "anchoa", "caballa", "jurel", "trucha", "emperador",
        "pez espada", "corvina", "gallo", "pescadilla", "chipirón", "chipiron",
        "calamar", "sepia", "choco", "gamba", "langostino", "cigala", "bogavante",
        "langosta", "nécora", "necora", "centollo", "mejillón", "mejillon",
        "almeja", "berberecho", "navaja", "zamburiña", "zamburina", "vieira",
        "ostras", "surimi", "gulas", "ceviche", "tataki de atún", "tartar de salmón"
    ]),
    ("Huevos", [
        "huevo", "huevos", "tortilla", "revuelto", "frittata", "quiche",
        "shakshuka", "huevos rotos", "huevos fritos", "huevos al plato", "huevos rellenos"
    ]),
    ("Aves", [
        "pollo", "pavo", "pato", "codorniz", "gallina", "pechuga",
        "alitas", "contramuslo", "pularda", "capón", "capon"
    ]),
    ("Carnes", [
        "carne", "ternera", "cerdo", "cordero", "cabrito", "solomillo",
        "lomo", "albóndigas", "albondigas", "hamburguesa", "filete", "chorizo",
        "jamón", "jamon", "bacon", "beicon", "costilla", "carrillera",
        "rabo de toro", "estofado", "cocido", "fabada", "callos", "cachopo",
        "san jacobo", "secreto ibérico", "presa ibérica", "entrecot", "chuletón"
    ]),
    ("Aperitivos y tapas", [
        "aperitivo", "tapa", "pincho", "pintxo", "croqueta", "empanadilla",
        "canapé", "canape", "paté", "pate", "hummus", "guacamole", "dip",
        "tosta", "montadito", "ensaladilla", "bravas", "nacho", "quesadilla",
        "bocado", "hojaldre", "rollito", "gilda", "banderilla", "picoteo"
    ]),
    ("Verduras y sopas", [
        "verdura", "hortaliza", "sopa", "crema de", "puré", "pure", "gazpacho",
        "salmorejo", "ensalada", "pisto", "calabacín", "calabacin", "berenjena",
        "brócoli", "brocoli", "coliflor", "espinaca", "acelga", "judías verdes",
        "alcachofa", "espárrago", "esparrago", "champiñón", "champinon", "seta",
        "patata", "lenteja", "garbanzo", "alubia", "potaje", "menestra", "caldo",
        "guiso de", "puerro", "calabaza", "zanahoria", "tomate relleno"
    ])
]

def clasificar_receta(receta):
    titulo = (receta.get("titulo") or "").lower()
    cat_antigua = (receta.get("categoria") or "").lower()
    texto_analisis = f"{titulo} {cat_antigua}"

    for categoria_nueva, palabras_clave in REGLAS_CATEGORIAS:
        for kw in palabras_clave:
            if re.search(r"\b" + re.escape(kw), texto_analisis):
                return categoria_nueva

    return "Varios"

def main():
    shutil.copy2(ARCHIVO_JSON, ARCHIVO_BACKUP)
    with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
        recetas = json.load(f)

    conteo = Counter()
    for r in recetas:
        nueva_cat = clasificar_receta(r)
        r["categoria"] = nueva_cat
        conteo[nueva_cat] += 1

    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(recetas, f, ensure_ascii=False, indent=2)

    print(f"✅ ¡Listo! {len(recetas)} recetas organizadas en tus 9 categorías:\n")
    orden = [
        "Pescados y mariscos", "Aperitivos y tapas", "Huevos",
        "Verduras y sopas", "Arroces y pasta", "Aves",
        "Carnes", "Postres y frutas", "Varios"
    ]
    for cat in orden:
        print(f"   • {cat}: {conteo[cat]} recetas")

if __name__ == "__main__":
    main()
