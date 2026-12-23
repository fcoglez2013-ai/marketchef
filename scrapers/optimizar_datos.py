@'
import json, re, shutil, unicodedata
from collections import Counter
from pathlib import Path

ruta_datos = Path("web/datos.json")
shutil.copy2(ruta_datos, "web/datos.json.bak_antes_dedup")
tam_antes = ruta_datos.stat().st_size

datos = json.loads(ruta_datos.read_text(encoding="utf-8"))

def norm(texto):
    s = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s.lower()).strip()

def calidad(p):
    return (
        1 if p.get("precio_unidad") is not None else 0,
        1 if p.get("imagen") else 0,
        1 if p.get("en_oferta") else 0,
        -(float(p.get("precio") or 999999)),
    )

unicos = {}
duplicados = 0
for p in datos:
    clave = (
        norm(p.get("supermercado")),
        norm(p.get("producto")),
        norm(p.get("seccion") or p.get("categoria")),
        norm(p.get("unidad_medida")),
    )
    if clave not in unicos:
        unicos[clave] = p
    else:
        duplicados += 1
        if calidad(p) > calidad(unicos[clave]):
            unicos[clave] = p

limpios = list(unicos.values())
json_compacto = json.dumps(limpios, ensure_ascii=False, separators=(",", ":"))
ruta_datos.write_text(json_compacto, encoding="utf-8")
tam_despues = ruta_datos.stat().st_size

carpeta_super = Path("web/datos_super")
carpeta_super.mkdir(exist_ok=True)
por_super = {}
for p in limpios:
    s = p.get("supermercado") or "Otros"
    por_super.setdefault(s, []).append(p)

manifest = {}
for s, lista in sorted(por_super.items()):
    slug = re.sub(r"[^a-z0-9]+", "_", norm(s)).strip("_") or "otros"
    archivo = carpeta_super / f"{slug}.json"
    archivo.write_text(json.dumps(lista, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    manifest[s] = {"archivo": f"datos_super/{slug}.json", "productos": len(lista)}

(carpeta_super / "manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, separators=(",", ":")),
    encoding="utf-8",
)

print(f"Antes: {len(datos)} | Duplicados quitados: {duplicados} | Final: {len(limpios)}")
print(f"Tamano datos.json: {tam_antes/1048576:.2f} MB -> {tam_despues/1048576:.2f} MB")
print("Por supermercado:", Counter(p.get("supermercado") for p in limpios))
'@ | Set-Content -Encoding UTF8 optimizar_datos.py ; python optimizar_datos.py
