"""Arma el PDF de evidencias de la Evaluación N° 4.

Uso (desde la raíz del proyecto, con el entorno virtual activo):
    pip install fpdf2
    python evidencias/armar_pdf_eva4.py

Las capturas se leen desde evidencias/capturas_eva4. Cada evidencia se busca por el
nombre del archivo (sin extensión) y se ordena según la lista EVIDENCIAS de abajo,
que sigue el orden de las evidencias pedidas en la evaluación. Si falta una captura,
el script avisa y sigue con las demás.
"""
from datetime import date
from pathlib import Path

from fpdf import FPDF

ESTUDIANTE = "Erik Jara"
REPOSITORIO = "https://github.com/Nsub272/gestion_inmobiliaria_api"
TITULO = "Evaluación N° 4 - Programación Backend"
SUBTITULO = "Seguridad, autenticación, permisos y documentación de APIs"

CARPETA = Path(__file__).parent / "capturas_eva4"
SALIDA = Path(__file__).parent.parent / "Evidencias_Evaluacion_4.pdf"
EXTENSIONES = {".png", ".jpg", ".jpeg"}

# (nombre del archivo sin extensión, título de la página, descripción)
# Ajusta las descripciones si alguna captura muestra otra cosa.
EVIDENCIAS = [
    (
        "login",
        "Login exitoso",
        "Pantalla de ingreso en http://127.0.0.1:8000/login/. En la consola del servidor se "
        "registra el POST /login/ con respuesta 302 (ingreso correcto) y el acceso posterior "
        "a /gestion/propiedades/ con 200.",
    ),
    (
        "logout",
        "Logout exitoso",
        "Cierre de sesión con el botón «Cerrar sesión» (POST /logout/ con 302 en la consola) "
        "y regreso a la pantalla /login/.",
    ),
    (
        "recurso_protegido",
        "Acceso a recursos protegidos con sesión iniciada",
        "Con la sesión iniciada, el panel /gestion/propiedades/ responde 200. La URL y el "
        "registro de la consola están visibles.",
    ),
    (
        "redireccion a login",
        "Acceso a recursos protegidos: redirección al login",
        "Al abrir /gestion/propiedades/ sin sesión, el sistema redirige a "
        "/login/?next=/gestion/propiedades/ (302 en la consola).",
    ),
    (
        "error 403",
        "Acceso denegado por permisos insuficientes",
        "Usuario con sesión iniciada pero sin permiso sobre contratos: /gestion/contratos/ "
        "responde 403 con la página personalizada, y la consola registra el 403.",
    ),
    (
        "grupo_administrador",
        "Administración de grupos y permisos: Administrador",
        "Grupo Administrador en el panel /admin/ con sus 32 permisos (ver, crear, editar y "
        "eliminar en las 8 entidades), creado con python manage.py crear_grupos.",
    ),
    (
        "grupo agente",
        "Administración de grupos y permisos: Agente",
        "Grupo Agente en el panel /admin/ con sus 16 permisos (ver todo, y crear y editar "
        "propietarios, clientes, propiedades y contratos).",
    ),
    (
        "grupo_lectura",
        "Administración de grupos y permisos: Solo lectura",
        "Grupo Solo lectura en el panel /admin/ con sus 8 permisos (solo ver las 8 entidades).",
    ),
    (
        "swagger_login",
        "Swagger operativo con sesión iniciada",
        "Documentación Swagger en http://127.0.0.1:8000/swagger/ con la sesión iniciada, "
        "con los endpoints de la API y el registro de la consola visible.",
    ),
    (
        "swagger_logout",
        "Swagger sin sesión iniciada",
        "Documentación Swagger en /swagger/ sin sesión: la documentación se muestra, pero los "
        "endpoints protegidos responden 403.",
    ),
    (
        "redoc",
        "ReDoc operativo",
        "Documentación ReDoc en http://127.0.0.1:8000/redoc/ con los recursos de la API y el "
        "registro de la consola visible.",
    ),
]


def buscar(nombre):
    """Devuelve la ruta de la captura cuyo nombre (sin extensión) coincide, o None."""
    if not CARPETA.is_dir():
        return None
    for ruta in CARPETA.iterdir():
        if ruta.suffix.lower() in EXTENSIONES and ruta.stem.lower() == nombre.lower():
            return ruta
    return None


def main():
    if not CARPETA.is_dir():
        raise SystemExit(f"No existe la carpeta de capturas: {CARPETA}")

    paginas, faltantes = [], []
    for nombre, titulo, descripcion in EVIDENCIAS:
        ruta = buscar(nombre)
        if ruta is None:
            faltantes.append(nombre)
        else:
            paginas.append((ruta, titulo, descripcion))

    if not paginas:
        raise SystemExit(f"No se encontró ninguna captura en {CARPETA}")

    usadas = {ruta.name for ruta, _, _ in paginas}
    sin_usar = sorted(
        p.name for p in CARPETA.iterdir() if p.suffix.lower() in EXTENSIONES and p.name not in usadas
    )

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
    for linea in (
        f"Estudiante: {ESTUDIANTE}",
        "Asignatura: Programación Backend",
        f"Repositorio: {REPOSITORIO}",
        f"Fecha: {date.today():%d-%m-%Y}",
        f"Total de evidencias: {len(paginas)}",
    ):
        pdf.cell(0, 8, linea, align="C", new_x="LMARGIN", new_y="NEXT")

    # Índice
    pdf.add_page()
    pdf.set_font("helvetica", "B", 20)
    pdf.set_xy(10, 12)
    pdf.cell(0, 10, "Índice de evidencias", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("helvetica", "", 12)
    for numero, (_, titulo, _) in enumerate(paginas, start=1):
        pdf.set_x(14)
        pdf.cell(0, 8, f"{numero}. {titulo}", new_x="LMARGIN", new_y="NEXT")

    # Una página por captura
    ancho_max, alto_max = 277, 170
    for numero, (ruta, titulo, descripcion) in enumerate(paginas, start=1):
        pdf.add_page()
        pdf.set_font("helvetica", "B", 15)
        pdf.set_xy(10, 8)
        pdf.cell(0, 9, f"Evidencia {numero}: {titulo}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "", 9)
        pdf.set_x(10)
        pdf.multi_cell(277, 5, descripcion, new_x="LMARGIN", new_y="NEXT")
        pdf.set_x(10)
        pdf.cell(0, 5, f"Archivo: {ruta.name}")
        # w y h definen la caja máxima; keep_aspect_ratio conserva la proporción de la captura
        pdf.image(str(ruta), x=10, y=32, w=ancho_max, h=alto_max, keep_aspect_ratio=True)

    pdf.output(str(SALIDA))
    print(f"PDF generado: {SALIDA} ({len(paginas)} evidencias)")
    if faltantes:
        print("Capturas que faltan (nombre sin extensión): " + ", ".join(faltantes))
    if sin_usar:
        print("Imágenes de la carpeta que no están en la lista: " + ", ".join(sin_usar))


if __name__ == "__main__":
    main()