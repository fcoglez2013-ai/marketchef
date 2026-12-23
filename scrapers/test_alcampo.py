import json
import re
import ssl
import urllib.request

ctx = ssl._create_unverified_context()
req = urllib.request.Request("https://alcampo.es", headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, context=ctx, timeout=15).read().decode("utf-8", errors="ignore")

print("Enlace categorías:", sorted(set(re.findall(r'/categories/[^"\']+', html)))[:15])
print("Variables window:", re.findall(r'window\.[a-zA-Z0-9_]+\s*=', html)[:10])

m = re.search(r'window\.__INITIAL_STATE__\s*=\s*(\{.*?\});?\s*</script>', html, re.S)
if m:
    data = json.loads(m.group(1))
    print("Claves JSON:", list(data.keys()))
