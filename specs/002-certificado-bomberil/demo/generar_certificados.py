"""Genera los PDF de muestra de la demo (HTML -> PDF con Chrome sin interfaz).

Uso: python -I generar_certificados.py
Deja los .html y .pdf en esta carpeta (no se versionan). Persona ficticia y
marca de agua «MUESTRA · SIN VALIDEZ»: ver ../demo.md.
"""
import io, subprocess, sys, pathlib

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
AQUI = pathlib.Path(__file__).resolve().parent
LOGO = "https://res.cloudinary.com/dxpt1bcki/image/upload/f_auto,q_auto,w_512/v1/bomberos-restrepo/logo-bomberos"

CERTS = [
    dict(archivo="demo-primeros-auxilios", numero="DEMO-2026-001", curso="Curso básico de primeros auxilios",
         horas="16", realizado="del 1 al 5 de diciembre de 2026", expedido="7 de diciembre de 2026"),
    dict(archivo="demo-extintores", numero="DEMO-2026-002", curso="Manejo y uso de extintores portátiles",
         horas="8", realizado="el 20 de noviembre de 2026", expedido="20 de noviembre de 2026"),
]

PLANTILLA = """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<style>
@page {{ size: 279.4mm 215.9mm; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 279.4mm; height: 215.9mm; }}
body {{ font-family: "Segoe UI", Arial, sans-serif; color: #1B2A4A; background: #fff; }}
.hoja {{ position: relative; width: 100%; height: 100%; padding: 14mm; }}
.marco {{ position: relative; height: 100%; border: 3mm solid #1B2A4A; outline: 1mm solid #F2A900; outline-offset: -6mm;
          padding: 14mm 22mm 10mm; text-align: center; overflow: hidden; }}
.agua {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; pointer-events: none; }}
.agua span {{ transform: rotate(-24deg); font-size: 44pt; font-weight: 800; letter-spacing: 3pt; color: rgba(200,16,46,.10); white-space: nowrap; }}
.logo {{ height: 30mm; }}
.entidad {{ margin-top: 3mm; font-size: 15pt; font-weight: 800; letter-spacing: 1.5pt; }}
.nit {{ font-size: 9.5pt; color: #4a5672; margin-top: 1mm; }}
.certifica {{ margin-top: 8mm; font-size: 12pt; letter-spacing: 6pt; font-weight: 700; color: #C8102E; }}
.nombre {{ margin-top: 4mm; font-size: 30pt; font-weight: 800; }}
.linea {{ width: 150mm; height: .6mm; background: #F2A900; margin: 2mm auto 0; }}
.texto {{ margin-top: 4mm; font-size: 12.5pt; line-height: 1.55; }}
.curso {{ margin-top: 2mm; font-size: 19pt; font-weight: 800; }}
.datos {{ margin-top: 4mm; font-size: 10.5pt; color: #4a5672; }}
.firmas {{ position: absolute; left: 22mm; right: 22mm; bottom: 20mm; display: flex; justify-content: space-around; }}
.firma {{ width: 70mm; border-top: .4mm solid #1B2A4A; padding-top: 2mm; font-size: 10pt; }}
.firma b {{ display: block; font-size: 10.5pt; }}
.pie {{ position: absolute; left: 0; right: 0; bottom: 8mm; font-size: 8.5pt; color: #C8102E; font-weight: 700; }}
</style></head><body><div class="hoja"><div class="marco">
<div class="agua"><span>MUESTRA · SIN VALIDEZ</span></div>
<img class="logo" src="{logo}" alt="">
<div class="entidad">CUERPO DE BOMBEROS VOLUNTARIOS DE RESTREPO</div>
<div class="nit">Restrepo, Meta · NIT 822006554-8</div>
<div class="certifica">CERTIFICA QUE</div>
<div class="nombre">{nombre}</div>
<div class="linea"></div>
<p class="texto">identificada con cédula de ciudadanía n.º {cedula}, asistió y aprobó el</p>
<div class="curso">{curso}</div>
<p class="datos">Intensidad: {horas} horas · Realizado {realizado} en Restrepo (Meta)<br>
Expedido el {expedido} · Certificado n.º {numero}</p>
<div class="firmas">
  <div class="firma"><b>Comandante</b>Cuerpo de Bomberos Voluntarios</div>
  <div class="firma"><b>Coordinación de capacitación</b>Cuerpo de Bomberos Voluntarios</div>
</div>
<div class="pie">DOCUMENTO DE DEMOSTRACIÓN DEL PORTAL DE CERTIFICADOS · PERSONA FICTICIA · NO CERTIFICA NINGUNA FORMACIÓN</div>
</div></div></body></html>"""

for c in CERTS:
    html = PLANTILLA.format(logo=LOGO, nombre="Ana María Ejemplo", cedula="1.234.567.890", **{k: v for k, v in c.items() if k != "archivo"})
    ruta_html = AQUI / f"{c['archivo']}.html"
    ruta_html.write_text(html, encoding="utf-8")
    ruta_pdf = AQUI / f"{c['archivo']}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=8000", f"--print-to-pdf={ruta_pdf}", ruta_html.as_uri()],
                   check=True, capture_output=True, timeout=120)
    print(ruta_pdf, ruta_pdf.stat().st_size)
