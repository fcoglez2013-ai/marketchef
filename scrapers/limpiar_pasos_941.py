import json
import re

ARCHIVO = "web/recetas_cocina_limpias.json"

VERBOS_INFINITIVO = [
    (r"\bpelamos\b", "Pelar"), (r"\btroceamos\b", "Trocear"), (r"\bcortamos\b", "Cortar"),
    (r"\bpicamos\b", "Picar"), (r"\bcocemos\b", "Cocer"), (r"\bhervimos\b", "Hervir"),
    (r"\bescurrimos\b", "Escurrir"), (r"\bchafamos\b", "Chafar"), (r"\btrituramos\b", "Triturar"),
    (r"\bbatimos\b", "Batir"), (r"\bmezclamos\b", "Mezclar"), (r"\bremovemos\b", "Remover"),
    (r"\bcalentamos\b", "Calentar"), (r"\bsofreímos\b", "Sofreír"), (r"\bpochamos\b", "Pochar"),
    (r"\bdoramos\b", "Dorar"), (r"\bfreímos\b", "Freír"), (r"\bsalteamos\b", "Saltear"),
    (r"\bañadimos\b", "Añadir"), (r"\bincorporamos\b", "Incorporar"), (r"\bagregamos\b", "Agregar"),
    (r"\bretiramos\b", "Retirar"), (r"\breservamos\b", "Reservar"), (r"\bhorneamos\b", "Hornear"),
    (r"\bservimos\b", "Servir"), (r"\bsalpimentamos\b", "Salpimentar"), (r"\bdejamos\b", "Dejar"),
    (r"\bcubrimos\b", "Cubrir"), (r"\btapamos\b", "Tapar"), (r"\bcolamos\b", "Colar")
]

def esquematizar_paso(texto):
    t = re.sub(r"\s+", " ", str(texto)).strip()
    # Eliminar introducciones narrativas típicas de blog
    t = re.sub(r"^(en primer lugar|para empezar|lo primero que haremos será|a continuación|por último|finalmente)[,\s]+", "", t, flags=re.IGNORECASE)
    for patron, infinitivo in VERBOS_INFINITIVO:
        t = re.sub(patron, infinitivo, t, flags=re.IGNORECASE)
    if t:
        t = t[0].upper() + t[1:]
    if not t.endswith("."):
        t += "."
    return t

with open(ARCHIVO, "r", encoding="utf-8") as f:
    recetas = json.load(f)

for r in recetas:
    pasos_orig = r.get("pasos", [])
    r["pasos"] = [esquematizar_paso(p) for p in pasos_orig if len(str(p).strip()) > 8]

with open(ARCHIVO, "w", encoding="utf-8") as f:
    json.dump(recetas, f, ensure_ascii=False, indent=2)

print(f"✅ ¡Listo! {len(recetas)} recetas transformadas a formato técnico en {ARCHIVO}")
