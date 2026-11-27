"""Arma el PDF de evidencias a partir de las capturas de la carpeta evidencias/capturas.

Uso (desde la raíz del proyecto):
    python evidencias/armar_pdf.py

Las imágenes se ordenan por nombre. El título de cada página sale del nombre del archivo:
    01_ListView_listado_de_regiones.png  ->  "ListView listado de regiones"
"""
from datetime import date
from pathlib import Path

from fpdf import FPDF

ESTUDIANTE = "Erik Jara"
REPOSITORIO = "https://github.com/Nsub272/gestion_inmobiliaria_api"
TITULO = "Evaluación N° 3 - Programación Backend"
SUBTITULO = "CRUD manual y navegación dentro de la aplicación"

CARPETA = Path(__file__).parent / "capturas"
SALIDA = Path(__file__).parent.parent / "Evidencias_Evaluacion_3.pdf"
EXTENSIONES = {".png", ".jpg", ".jpeg"}


def titulo_de(archivo):
    partes = archivo.stem.split("_", 1)
    texto = partes[1] if len(partes) == 2 and partes[0].isdigit() else archivo.stem
    return texto.replace("_", " ")


def main():
    imagenes = sorted(p for p in CARPETA.iterdir() if p.suffix.lower() in EXTENSIONES)
    if not imagenes:
        raise SystemExit(f"No hay imágenes en {CARPETA}")

    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(False)

    # Portada
    pdf.add_page()
    pdf.set_font("helvetica", "B", 26)
    pdf.set_y(60)
    pdf.cell(0, 14, TITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 16)
    pdf.cell(0, 10, SUBTITULO, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(12)
    pdf.set_font("helvetica", "", 13)
    for linea in (f"Estudiante: {ESTUDIANTE}", "Asignatura: Programación Backend",
                  f"Repositorio: {REPOSITORIO}", f"Fecha: {date.today():%d-%m-%Y}",
                  f"Total de evidencias: {len(imagenes)}"):
        pdf.cell(0, 8, linea, align="C", new_x="LMARGIN", new_y="NEXT")

    # Una página por captura
    ancho_max, alto_max = 277, 175
    for numero, ruta in enumerate(imagenes, start=1):
        pdf.add_page()
        pdf.set_font("helvetica", "B", 15)
        pdf.set_xy(10, 8)
        pdf.cell(0, 9, f"Evidencia {numero}: {titulo_de(ruta)}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "", 9)
        pdf.set_x(10)
        pdf.cell(0, 5, f"Archivo: {ruta.name}")
        # w y h definen la caja máxima; keep_aspect_ratio conserva la proporción de la captura
        pdf.image(str(ruta), x=10, y=24, w=ancho_max, h=alto_max, keep_aspect_ratio=True)
    pdf.output(str(SALIDA))
    print(f"PDF generado: {SALIDA} ({len(imagenes)} evidencias)")


if __name__ == "__main__":
    main()