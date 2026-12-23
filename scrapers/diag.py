@'
import json
from collections import Counter

with open("web/datos.json", "r", encoding="utf-8") as f:
    datos = json.load(f)

print("TOTAL PRODUCTOS:", len(datos))
conteo = Counter(p.get("supermercado", "SIN_SUPER") for p in datos)
for sup, n in conteo.most_common():
    print(f"  - {sup}: {n}")

basicos = [
    "leche", "huevos", "pan", "aceite", "arroz", "pasta", "macarrones", "espaguetis",
    "pollo", "merluza", "salmon", "atun", "tomate", "patata", "cebolla", "ajo",
    "platano", "manzana", "naranja", "yogur", "queso", "mantequilla", "jamon",
    "azucar", "sal", "harina", "lentejas", "garbanzos", "cafe", "agua"
]

print("\nCOBERTURA DE BASICOS POR SUPERMERCADO:")
supers = sorted(conteo.keys())
for b in basicos:
    faltan = []
    for s in supers:
        encontrado = any(b in (p.get("producto") or "").lower()
                         .replace("á","a").replace("é","e").replace("í","i")
                         .replace("ó","o").replace("ú","u")
                         for p in datos if p.get("supermercado") == s)
        if not encontrado:
            faltan.append(s)
    if faltan:
        print(f"  * '{b}' FALTA en: {', '.join(faltan)}")
'@ | Set-Content -Encoding UTF8 diag.py; python diag.py
