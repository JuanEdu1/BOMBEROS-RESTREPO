"""Carga los cursos y certificados de muestra en el panel del portal.

Uso: python -I cargar_demo.py <URL del portal> <usuario del panel> <clave>
Antes: generar_certificados.py. Crea los cursos que falten; si un certificado
ya existe, el panel lo rechaza por duplicado y se informa como FALLA.
"""
import html, pathlib, re, sys
import requests

BASE = sys.argv[1].rstrip("/")
USUARIO, CLAVE = sys.argv[2], sys.argv[3]
AQUI = pathlib.Path(__file__).resolve().parent
PANEL = BASE + "/gestion"

s = requests.Session()
s.headers["User-Agent"] = "carga-demo"

def csrf(texto):
    m = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', texto)
    return m.group(1)

def enviar(url, datos, archivos=None):
    r = s.get(url, timeout=30)
    r.raise_for_status()
    datos = {"csrfmiddlewaretoken": csrf(r.text), **datos}
    return s.post(url, data=datos, files=archivos, headers={"Referer": url, "Origin": BASE}, timeout=60, allow_redirects=False)

def errores(texto):
    return [html.unescape(re.sub("<[^>]+>", " ", e)).strip() for e in re.findall(r'<ul class="errorlist[^"]*"[^>]*>(.*?)</ul>', texto, re.S)] + \
           [html.unescape(re.sub("<[^>]+>", " ", e)).strip() for e in re.findall(r'<p class="errornote">(.*?)</p>', texto, re.S)]

r = enviar(PANEL + "/login/?next=/gestion/", {"username": USUARIO, "password": CLAVE, "next": "/gestion/"})
if r.status_code != 302:
    sys.exit("No se pudo entrar al panel: " + "; ".join(errores(r.text)))
print("Sesión en el panel: OK")

def cursos_disponibles():
    alta = s.get(PANEL + "/bomberil/certificadobomberil/add/", timeout=30).text
    return {html.unescape(t).strip(): v for v, t in re.findall(r'<option value="(\d+)"[^>]*>([^<]+)</option>', alta)}

CURSOS = [("Curso básico de primeros auxilios", "24"), ("Manejo y uso de extintores portátiles", "12")]
opciones = cursos_disponibles()
for nombre, meses in CURSOS:
    if nombre in opciones:
        print("Curso ya existía:", nombre)
        continue
    r = enviar(PANEL + "/bomberil/tipocertificado/add/", {"nombre": nombre, "vigencia_meses": meses, "activo": "on", "_save": "Guardar"})
    print(("Curso creado: " if r.status_code == 302 else "FALLA curso: ") + nombre, "" if r.status_code == 302 else errores(r.text))
opciones = cursos_disponibles()

CERTS = [
    ("Curso básico de primeros auxilios", "DEMO-2026-001", "07/12/2026", "demo-primeros-auxilios.pdf"),
    ("Manejo y uso de extintores portátiles", "DEMO-2026-002", "20/11/2026", "demo-extintores.pdf"),
]
for curso, numero, fecha, pdf in CERTS:
    datos = {
        "tipo_documento": "CC", "documento": "1.234.567.890", "nombre_titular": "Ana María Ejemplo",
        "tipo": opciones[curso], "numero": numero, "fecha_expedicion": fecha, "fecha_vencimiento": "",
        "observaciones": "Certificado de muestra para la demostración del portal. Persona ficticia.",
        "publicado": "on", "autorizacion_titular": "on", "_save": "Guardar",
    }
    with open(AQUI / pdf, "rb") as f:
        r = enviar(PANEL + "/bomberil/certificadobomberil/add/", datos, {"archivo": (pdf, f, "application/pdf")})
    print(("Certificado cargado: " if r.status_code == 302 else "FALLA certificado: ") + numero, "" if r.status_code == 302 else errores(r.text))
