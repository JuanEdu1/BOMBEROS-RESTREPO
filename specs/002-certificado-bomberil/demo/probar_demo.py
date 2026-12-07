"""Hace lo que hará una persona en la demo: consulta la cédula y descarga.

Uso: python -I probar_demo.py <URL del portal>
Cuenta como una consulta para el freno por IP (BOMBERIL_MAX_CONSULTAS).
"""
import re, sys, requests
BASE = sys.argv[1].rstrip("/")
s = requests.Session()
url = BASE + "/consulta/"
r = s.get(url, timeout=30)
token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', r.text).group(1)
r = s.post(url, data={"csrfmiddlewaretoken": token, "documento": "1234567890", "sitio_web": ""},
           headers={"Referer": url, "Origin": BASE}, timeout=30)
print("resultados:", r.status_code, r.url)
t = r.text
for c in ["Ana", "primeros auxilios", "extintores", "DEMO-2026-001", "DEMO-2026-002"]:
    print(f"  aparece {c!r}:", c in t)
enlaces = sorted(set(re.findall(r'href="(/consulta/certificado/[0-9]+/descargar/)"', t)))
print("  enlaces de descarga:", len(enlaces))
for e in enlaces:
    d = s.get(BASE + e, timeout=60)
    print("  descarga", e, d.status_code, d.headers.get("Content-Type"), len(d.content), "bytes", d.content[:5])
