"""Genera el corpus de documentos de prueba de Rewrif.

Uso (desde esta carpeta):

    pip install -r requirements-corpus.txt
    python generar_corpus.py

Todo el contenido es ficticio: personas, instituciones, estudios y DOI inventados.
El script escribe los documentos y `esperado.json`, que guarda la respuesta correcta de
cada uno (el "oráculo"). Las respuestas están escritas a mano en este archivo, no se
calculan: si las calculara un programa, la prueba heredaría los errores de ese programa.
"""

from __future__ import annotations

import io
import json
import random
import re
import textwrap
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import reportlab
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont
from reportlab import rl_config
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    FrameBreak,
    NextPageTemplate,
    PageTemplate,
    Paragraph,
    SimpleDocTemplate,
)

AQUI = Path(__file__).resolve().parent
FECHA = datetime(2026, 1, 1)
AUTOR = "Corpus de prueba de Rewrif (ficticio)"
SEMILLA = 7

rl_config.invariant = 1  # PDF sin fecha de creación: el resultado no cambia entre ejecuciones


# ---------------------------------------------------------------------------
# Contenido
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Bloque:
    """Una pieza del documento. En `texto`, *así* marca la cursiva."""

    tipo: str  # titulo | parrafo | trampa | cabecera_referencias | referencia
    texto: str
    nivel: int = 0


def titulo(nivel: int, texto: str) -> Bloque:
    return Bloque("titulo", texto, nivel)


PARRAFOS = [
    "Este documento es ficticio y se escribió solo para probar programas. Describe un estudio "
    "inventado sobre los hábitos de lectura de estudiantes de la Universidad Ejemplo, una "
    "institución que no existe.",
    "La lectura frecuente se relaciona con un mejor desempeño en las tareas escritas "
    "(Álvarez, 2019). Sin embargo, pocos estudios distinguen entre leer por obligación y leer "
    "por interés, una diferencia que aquí se considera central.",
    "Benítez (2018) describe la biblioteca como un lugar de encuentro y no solo de consulta. "
    "Esa idea cambia la forma de medir su uso: contar préstamos deja fuera a quienes van a "
    "estudiar, conversar o trabajar en grupo.",
    "Participaron 120 estudiantes de primer semestre, seleccionados al azar entre quienes "
    "aceptaron la invitación. Cada persona respondió un cuestionario de 15 preguntas y llevó "
    "un registro de lectura durante cuatro semanas.",
    "El registro incluía el título leído, el tiempo dedicado y el motivo de la lectura. Se "
    "descartaron 8 registros incompletos, de modo que el análisis final reúne 112 casos.",
    "Los resultados muestran que el 62 % leyó al menos tres veces por semana. El tiempo medio "
    "por sesión fue de 28 minutos, con diferencias notables entre quienes leían en papel y "
    "quienes leían en pantalla.",
    "Estas diferencias coinciden con lo observado en trabajos anteriores (Benítez y Duarte, "
    "2017; Noguera, 2015), aunque el tamaño de la muestra obliga a interpretarlas con cautela.",
    "Una limitación del estudio es que los registros dependen de la memoria y de la sinceridad "
    "de cada participante. Un seguimiento más largo permitiría comprobar si los hábitos se "
    "mantienen después del primer semestre.",
    "En conclusión, conviene ofrecer espacios de lectura libre además de las lecturas "
    "obligatorias. La propuesta es sencilla, económica y puede evaluarse con los mismos "
    "instrumentos que se usaron en este trabajo.",
]

# Ya están en el orden correcto de APA 7. Casos incluidos a propósito:
# tilde inicial (Álvarez), autor institucional, mismo autor en varios años, 2020a y 2020b,
# autor solo antes que el mismo autor acompañado (aunque el año sea menor), partícula
# ("De la Cruz"), letra ñ entre la n y la o, y una obra sin fecha.
REFERENCIAS = [
    "Álvarez, M. (2019). *Leer para aprender: Hábitos de estudio en el primer semestre*. "
    "Editorial Ejemplo.",
    "Asociación Ficticia de Bibliotecas. (2021). *Informe anual de préstamo de libros*. "
    "https://example.com/informe-2021",
    "Benítez, C. (2018). *La biblioteca como lugar de encuentro*. Editorial Ejemplo.",
    "Benítez, C. (2020a). Lectura en pantalla y lectura en papel: Una comparación en "
    "estudiantes universitarios de primer semestre. *Revista Ejemplo de Lectura, 4*(2), 15–31. "
    "https://doi.org/10.0000/ejemplo.004",
    "Benítez, C. (2020b). Tiempo de lectura y rendimiento académico. *Revista Ejemplo de "
    "Lectura, 4*(3), 40–52. https://doi.org/10.0000/ejemplo.005",
    "Benítez, C., y Duarte, L. (2017). *Cuadernos de lectura compartida*. Editorial Ejemplo.",
    "De la Cruz, P. (2016). *Bibliotecas pequeñas, lectores grandes*. Ediciones Inventadas.",
    "Noguera, T. (2015). Motivos para leer. *Boletín Ejemplo de Educación, 9*(1), 3–18. "
    "https://doi.org/10.0000/ejemplo.008",
    "Ñustes, A. (2019). *Guía de registros de lectura*. Ediciones Inventadas.",
    "Ortega, J., Salas, V., y Prieto, H. (2022). Leer en grupo: Efectos de los clubes de "
    "lectura en la permanencia estudiantil. *Revista Ejemplo de Lectura, 6*(1), 77–95. "
    "https://doi.org/10.0000/ejemplo.010",
    "Quintero, D. (2014). *El cuestionario breve de hábitos lectores*. Editorial Ejemplo.",
    "Zapata, E. (s. f.). *Consejos para llevar un diario de lectura*. "
    "https://example.com/diario-de-lectura",
]


def parrafo(indice: int) -> Bloque:
    return Bloque("parrafo", PARRAFOS[indice])


def referencias(orden: list[int], cabecera: str = "Referencias") -> list[Bloque]:
    """Lista de referencias en el orden dado (posiciones de REFERENCIAS)."""
    return [
        Bloque("cabecera_referencias", cabecera),
        *(Bloque("referencia", REFERENCIAS[i]) for i in orden),
    ]


# ---------------------------------------------------------------------------
# Utilidades para .docx
# ---------------------------------------------------------------------------


def tramos(texto: str) -> list[tuple[str, bool]]:
    """Separa el texto en pares (tramo, es_cursiva)."""
    partes = re.split(r"\*([^*]+)\*", texto)
    return [(parte, i % 2 == 1) for i, parte in enumerate(partes) if parte]


def sin_marcas(texto: str) -> str:
    return texto.replace("*", "")


def poner_fuente(objeto: Any, nombre: str, puntos: float) -> None:
    """Cambia la fuente de un estilo o de un tramo, incluidas las fuentes del tema."""
    objeto.font.name = nombre
    objeto.font.size = Pt(puntos)
    fuentes = objeto.element.get_or_add_rPr().get_or_add_rFonts()
    for atributo in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        fuentes.attrib.pop(qn(f"w:{atributo}"), None)
    fuentes.set(qn("w:cs"), nombre)


def nuevo_docx(titulo_documento: str) -> Any:
    doc = Document()
    propiedades = doc.core_properties
    propiedades.author = propiedades.last_modified_by = AUTOR
    propiedades.title = titulo_documento
    propiedades.comments = "Contenido ficticio para pruebas automáticas."
    propiedades.created = propiedades.modified = FECHA
    return doc


def escribir_tramos(p: Any, texto: str) -> None:
    for tramo, cursiva in tramos(texto):
        p.add_run(tramo).italic = cursiva or None


def numero_de_pagina(doc: Any) -> None:
    p = doc.sections[0].header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run()
    for tipo, contenido in (("begin", None), (None, "PAGE"), ("end", None)):
        if tipo:
            elemento = OxmlElement("w:fldChar")
            elemento.set(qn("w:fldCharType"), tipo)
        else:
            elemento = OxmlElement("w:instrText")
            elemento.text = contenido
        run._r.append(elemento)


def empaquetar(entradas: dict[str, bytes]) -> bytes:
    """Escribe un ZIP con fechas fijas, para que regenerar no cambie los archivos."""
    salida = io.BytesIO()
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, datos in entradas.items():
            info = zipfile.ZipInfo(nombre, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, datos)
    return salida.getvalue()


def desempaquetar(datos: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(datos)) as z:
        return {nombre: z.read(nombre) for nombre in z.namelist()}


def a_bytes(doc: Any) -> bytes:
    memoria = io.BytesIO()
    doc.save(memoria)
    return empaquetar(desempaquetar(memoria.getvalue()))


def escribir_con_estilos(doc: Any, bloques: list[Bloque]) -> None:
    """Escribe los bloques usando los estilos de título de Word, sin formato manual."""
    for b in bloques:
        if b.tipo == "titulo":
            doc.add_paragraph(b.texto, style=f"Heading {b.nivel}")
        elif b.tipo == "cabecera_referencias":
            doc.add_paragraph(b.texto, style="Heading 1")
        else:
            escribir_tramos(doc.add_paragraph(), b.texto)


# ---------------------------------------------------------------------------
# Documentos .docx
# ---------------------------------------------------------------------------

BLOQUES_01 = [
    titulo(1, "Introducción"),
    parrafo(0),
    parrafo(1),
    titulo(1, "Método"),
    titulo(2, "Participantes"),
    parrafo(3),
    titulo(2, "Procedimiento"),
    parrafo(4),
    titulo(1, "Conclusiones"),
    parrafo(8),
    *referencias([0, 2, 5, 7]),
]


def docx_01_ideal() -> bytes:
    """Ya cumple APA 7: formatearlo no debería cambiar nada importante."""
    doc = nuevo_docx("Documento ideal")
    seccion = doc.sections[0]
    seccion.left_margin = seccion.right_margin = Cm(2.54)
    seccion.top_margin = seccion.bottom_margin = Cm(2.54)
    numero_de_pagina(doc)

    normal = doc.styles["Normal"]
    poner_fuente(normal, "Times New Roman", 12)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    normal.paragraph_format.space_before = normal.paragraph_format.space_after = Pt(0)
    for nivel in (1, 2):
        estilo = doc.styles[f"Heading {nivel}"]
        poner_fuente(estilo, "Times New Roman", 12)
        estilo.font.bold = True
        estilo.font.color.rgb = RGBColor(0, 0, 0)
        estilo.paragraph_format.space_before = estilo.paragraph_format.space_after = Pt(0)
    doc.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    escribir_con_estilos(doc, BLOQUES_01)
    for p, b in zip(doc.paragraphs, BLOQUES_01, strict=True):
        if b.tipo == "parrafo":
            p.paragraph_format.first_line_indent = Cm(1.27)
        elif b.tipo == "cabecera_referencias":
            p.paragraph_format.page_break_before = True
        elif b.tipo == "referencia":
            p.paragraph_format.left_indent = Cm(1.27)
            p.paragraph_format.first_line_indent = Cm(-1.27)
    return a_bytes(doc)


BLOQUES_02 = [
    titulo(1, "Introducción"),
    parrafo(0),
    parrafo(1),
    titulo(1, "Desarrollo"),
    parrafo(2),
    parrafo(5),
    parrafo(6),
    titulo(1, "Cierre"),
    parrafo(8),
    *referencias([7, 0, 5, 2]),
]


def docx_02_desordenado() -> bytes:
    """La estructura es correcta, pero casi todo el formato de página está mal."""
    doc = nuevo_docx("Documento con formato desordenado")
    seccion = doc.sections[0]
    seccion.left_margin, seccion.right_margin = Cm(3.7), Cm(1.5)
    seccion.top_margin, seccion.bottom_margin = Cm(1.2), Cm(3.0)
    fuentes = [("Comic Sans MS", 11), ("Arial", 13), ("Verdana", 9.5), ("Calibri", 14)]
    interlineados = [1.0, 1.15, 1.5]

    for i, b in enumerate(BLOQUES_02):
        if b.tipo in ("titulo", "cabecera_referencias"):
            doc.add_paragraph(b.texto, style="Heading 1")
            continue
        p = doc.add_paragraph()
        # Algunas personas hacen la sangría con espacios o con el tabulador
        if b.tipo == "parrafo":
            p.add_run("\t" if i % 2 else "     ")
        escribir_tramos(p, b.texto)
        for run in p.runs:
            poner_fuente(run, *fuentes[i % len(fuentes)])
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = interlineados[i % len(interlineados)]
        p.paragraph_format.space_after = Pt(14 if i % 2 else 3)
        doc.add_paragraph()  # línea vacía usada como separación
    return a_bytes(doc)


BLOQUES_03 = [
    titulo(1, "Marco de trabajo"),
    parrafo(0),
    titulo(2, "Conceptos"),
    parrafo(1),
    titulo(3, "Lectura voluntaria"),
    parrafo(2),
    titulo(4, "Motivos personales"),
    parrafo(7),
    titulo(5, "Lectura antes de dormir"),
    parrafo(5),
    titulo(5, "Lectura en el transporte"),
    parrafo(6),
    titulo(4, "Motivos sociales"),
    parrafo(2),
    titulo(3, "Lectura obligatoria"),
    parrafo(4),
    titulo(2, "Instrumentos"),
    parrafo(3),
    titulo(1, "Conclusiones"),
    parrafo(8),
    *referencias([2, 5, 7]),
]


def docx_03_cinco_niveles() -> bytes:
    """Cinco niveles con los identificadores de estilo que usa Word en español."""
    doc = nuevo_docx("Documento con títulos de cinco niveles")
    nuevos = {f"Heading{n}": f"Ttulo{n}" for n in range(1, 10)}
    for elemento in doc.styles.element.iter():
        for atributo in (qn("w:styleId"), qn("w:val")):
            if elemento.get(atributo) in nuevos:
                elemento.set(atributo, nuevos[elemento.get(atributo)])
    escribir_con_estilos(doc, BLOQUES_03)
    return a_bytes(doc)


BLOQUES_04 = [
    titulo(1, "Introducción"),
    parrafo(0),
    titulo(1, "Método"),
    titulo(2, "Participantes"),
    parrafo(3),
    Bloque("trampa", "Todas las respuestas fueron anónimas y voluntarias."),
    titulo(2, "Instrumentos"),
    titulo(3, "Registro de lectura"),
    parrafo(4),
    Bloque("trampa", "Nota: los registros incompletos no se incluyeron en el análisis."),
    titulo(1, "CONCLUSIONES"),
    parrafo(8),
    *referencias([0, 2, 7]),
]


def docx_04_titulos_falsos() -> bytes:
    """Títulos hechos a mano con negrita y tamaño: no usan ningún estilo de Word."""
    doc = nuevo_docx("Documento con títulos hechos a mano")
    tamanos = {1: 16, 2: 14, 3: 12}
    for b in BLOQUES_04:
        p = doc.add_paragraph()
        if b.tipo in ("titulo", "cabecera_referencias"):
            nivel = b.nivel or 1
            run = p.add_run(b.texto)
            run.bold = True
            run.italic = True if nivel == 3 else None
            run.font.size = Pt(tamanos[nivel])
            if nivel == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif b.tipo == "trampa":
            p.add_run(b.texto).bold = True
        else:
            escribir_tramos(p, b.texto)
    return a_bytes(doc)


BLOQUES_05 = [
    titulo(1, "Introducción"),
    parrafo(0),
    parrafo(6),
    *referencias([9, 4, 11, 0, 5, 8, 2, 6, 1, 10, 3, 7], cabecera="Bibliografía"),
]


def docx_05_referencias() -> bytes:
    """Doce referencias sin orden ni sangría, bajo el título "Bibliografía"."""
    doc = nuevo_docx("Documento con referencias sin ordenar")
    escribir_con_estilos(doc, BLOQUES_05)
    return a_bytes(doc)


BLOQUES_06 = [
    titulo(1, "Resultados"),
    parrafo(0),
    titulo(2, "Frecuencia de lectura"),
    parrafo(5),
    titulo(2, "Propuestas"),
    parrafo(8),
    *referencias([0, 7]),
]
TABLA_06 = [
    ["Frecuencia", "Participantes", "Porcentaje"],
    ["Tres o más veces por semana", "69", "62 %"],
    ["Una o dos veces por semana", "31", "28 %"],
    ["Menos de una vez por semana", "12", "11 %"],
]
LISTA_06 = [
    "Abrir una sala de lectura libre.",
    "Crear un club de lectura por facultad.",
    "Repetir la encuesta cada semestre.",
]


def grafica() -> io.BytesIO:
    imagen = Image.new("RGB", (640, 320), "white")
    dibujo = ImageDraw.Draw(imagen)
    dibujo.line([(50, 20), (50, 280), (610, 280)], fill="black", width=3)
    for i, valor in enumerate((62, 28, 11)):
        x = 100 + i * 170
        dibujo.rectangle([x, 280 - valor * 4, x + 100, 279], fill=(70, 110, 160))
    memoria = io.BytesIO()
    imagen.save(memoria, "PNG")
    memoria.seek(0)
    return memoria


def docx_06_tabla_e_imagen() -> bytes:
    """Contenido que el MVP no formatea, pero que tampoco debe perder."""
    doc = nuevo_docx("Documento con tabla, imagen y lista")
    escribir_con_estilos(doc, BLOQUES_06[:4])
    tabla = doc.add_table(rows=0, cols=3, style="Table Grid")
    for fila in TABLA_06:
        for celda, texto in zip(tabla.add_row().cells, fila, strict=True):
            celda.text = texto
    doc.add_picture(grafica(), width=Cm(11))
    escribir_con_estilos(doc, BLOQUES_06[4:6])
    for elemento in LISTA_06:
        doc.add_paragraph(elemento, style="List Bullet")
    escribir_con_estilos(doc, BLOQUES_06[6:])
    return a_bytes(doc)


# ---------------------------------------------------------------------------
# Documentos .pdf
# ---------------------------------------------------------------------------


def estilo(nombre: str, **opciones: Any) -> ParagraphStyle:
    base: dict[str, Any] = {"fontName": "Times-Roman", "fontSize": 11, "leading": 14}
    return ParagraphStyle(nombre, **(base | opciones))


def a_reportlab(bloques: list[Bloque], cuerpo: float) -> list[Any]:
    interlinea = cuerpo * 1.3
    estilos = {
        1: estilo("t1", fontName="Times-Bold", fontSize=cuerpo + 5, leading=(cuerpo + 5) * 1.2,
                  spaceBefore=12, spaceAfter=6, keepWithNext=1),
        2: estilo("t2", fontName="Times-Bold", fontSize=cuerpo + 2, leading=(cuerpo + 2) * 1.2,
                  spaceBefore=8, spaceAfter=4, keepWithNext=1),
    }
    texto = estilo("texto", fontSize=cuerpo, leading=interlinea, alignment=TA_JUSTIFY,
                   firstLineIndent=14, spaceAfter=4)
    referencia = estilo("referencia", fontSize=cuerpo, leading=interlinea, spaceAfter=5)
    flujo = []
    for b in bloques:
        contenido = "".join(f"<i>{t}</i>" if cursiva else t for t, cursiva in tramos(b.texto))
        if b.tipo in ("titulo", "cabecera_referencias"):
            flujo.append(Paragraph(contenido, estilos[b.nivel or 1]))
        else:
            flujo.append(Paragraph(contenido, referencia if b.tipo == "referencia" else texto))
    return flujo


def pie_de_pagina(lienzo: Any, doc: Any) -> None:
    lienzo.setFont("Times-Roman", 9)
    lienzo.drawCentredString(letter[0] / 2, 1.3 * cm, f"Página {doc.page}")


BLOQUES_07 = [
    titulo(1, "Introducción"),
    parrafo(0),
    parrafo(1),
    parrafo(2),
    titulo(1, "Método"),
    titulo(2, "Participantes"),
    parrafo(3),
    titulo(2, "Procedimiento"),
    parrafo(4),
    titulo(1, "Resultados"),
    parrafo(5),
    parrafo(6),
    titulo(1, "Conclusiones"),
    parrafo(7),
    parrafo(8),
    *referencias([5, 0, 7, 2]),
]


def pdf_07_simple() -> bytes:
    memoria = io.BytesIO()
    doc = SimpleDocTemplate(memoria, pagesize=letter, title="PDF simple", author=AUTOR,
                            leftMargin=3 * cm, rightMargin=3 * cm)
    doc.build(a_reportlab(BLOQUES_07, 12), onFirstPage=pie_de_pagina, onLaterPages=pie_de_pagina)
    return memoria.getvalue()


TITULO_08 = "Hábitos de lectura en la Universidad Ejemplo"
ENCABEZADO_08 = "Revista Ejemplo de Lectura, 8(1)"
BLOQUES_08 = [
    titulo(1, "Introducción"),
    parrafo(0),
    parrafo(1),
    parrafo(2),
    titulo(1, "Método"),
    parrafo(3),
    parrafo(4),
    titulo(1, "Resultados"),
    parrafo(5),
    parrafo(6),
    parrafo(7),
    titulo(1, "Conclusiones"),
    parrafo(8),
    *referencias([0, 2, 3, 5, 7, 9]),
]


def pdf_08_dos_columnas() -> bytes:
    ancho, alto = letter
    margen, separacion = 2 * cm, 0.8 * cm
    columna = (ancho - 2 * margen - separacion) / 2

    def marcos(tope: float) -> list[Frame]:
        medidas = {"y1": 2 * cm, "width": columna, "height": tope - 2 * cm,
                   "leftPadding": 0, "rightPadding": 0}
        return [Frame(margen + i * (columna + separacion), id=f"c{i}", **medidas) for i in (0, 1)]

    def decorar(lienzo: Any, doc: Any) -> None:
        lienzo.setFont("Times-Italic", 9)
        lienzo.drawString(margen, alto - 1.3 * cm, ENCABEZADO_08)
        pie_de_pagina(lienzo, doc)

    memoria = io.BytesIO()
    doc = BaseDocTemplate(memoria, pagesize=letter, title="PDF a dos columnas", author=AUTOR)
    marco_titulo = Frame(margen, alto - 4 * cm, ancho - 2 * margen, 2 * cm, id="titulo")
    doc.addPageTemplates([
        PageTemplate("primera", [marco_titulo, *marcos(alto - 4.2 * cm)], onPage=decorar),
        PageTemplate("resto", marcos(alto - 2 * cm), onPage=decorar),
    ])
    estilo_titulo = estilo("principal", fontName="Times-Bold", fontSize=20, leading=24,
                           alignment=TA_CENTER)
    doc.build([NextPageTemplate("resto"), Paragraph(TITULO_08, estilo_titulo), FrameBreak(),
               *a_reportlab(BLOQUES_08, 10)])
    return memoria.getvalue()


def pdf_09_escaneado() -> bytes:
    """Dos páginas que son fotos del texto: no hay ni una letra seleccionable."""
    fuente = ImageFont.truetype(str(Path(reportlab.__file__).parent / "fonts" / "Vera.ttf"), 22)
    azar = random.Random(SEMILLA)
    memoria = io.BytesIO()
    lienzo = canvas.Canvas(memoria, pagesize=letter)
    lienzo.setTitle("PDF escaneado")
    lienzo.setAuthor(AUTOR)
    for grupo in (PARRAFOS[:5], PARRAFOS[5:]):
        pagina = Image.new("L", (1275, 1650), 250)
        dibujo = ImageDraw.Draw(pagina)
        y = 150
        for texto in grupo:
            for linea in textwrap.wrap(texto, 80):
                dibujo.text((150, y), linea, font=fuente, fill=40)
                y += 38
            y += 30
        for _ in range(2500):  # motas de polvo
            dibujo.point((azar.randrange(1275), azar.randrange(1650)), fill=azar.randrange(90, 200))
        pagina = pagina.rotate(
            azar.uniform(-1, 1), fillcolor=250, resample=Image.Resampling.BILINEAR)
        jpeg = io.BytesIO()
        pagina.save(jpeg, "JPEG", quality=55)
        jpeg.seek(0)
        lienzo.drawImage(ImageReader(jpeg), 0, 0, *letter)
        lienzo.showPage()
    lienzo.save()
    return memoria.getvalue()


# ---------------------------------------------------------------------------
# Archivos para las pruebas de seguridad (inofensivos)
# ---------------------------------------------------------------------------


def docx_minimo() -> dict[str, bytes]:
    doc = nuevo_docx("Archivo de prueba de seguridad")
    doc.add_paragraph(PARRAFOS[0])
    return desempaquetar(a_bytes(doc))


def reemplazar(entradas: dict[str, bytes], nombre: str, viejo: bytes, nuevo: bytes) -> None:
    if entradas[nombre].count(viejo) != 1:
        raise ValueError(f"Se esperaba {viejo!r} una sola vez en {nombre}")
    entradas[nombre] = entradas[nombre].replace(viejo, nuevo)


def seg_extension_falsa() -> bytes:
    """Empieza como un ejecutable de Windows (MZ), pero es solo texto: no se puede ejecutar."""
    return b"MZ" + b"Archivo de prueba de Rewrif. No es un programa.\n" * 20


def seg_zip_bomb() -> bytes:
    """8 MB de ceros que comprimidos ocupan unos pocos KB."""
    entradas = docx_minimo()
    entradas["word/media/relleno.bin"] = bytes(8 * 1024 * 1024)
    return empaquetar(entradas)


def seg_xxe() -> bytes:
    """Declara una entidad externa que apunta a un archivo que no existe."""
    entradas = docx_minimo()
    documento = entradas["word/document.xml"]
    corte = documento.index(b"?>") + 2
    dtd = (b'\n<!DOCTYPE documento [<!ENTITY canario SYSTEM '
           b'"file:///rewrif-archivo-canario-que-no-existe.txt">]>')
    entradas["word/document.xml"] = documento[:corte] + dtd + documento[corte:]
    reemplazar(entradas, "word/document.xml", b"Este documento es ficticio",
               b"&canario; Este documento es ficticio")
    return empaquetar(entradas)


def seg_macros() -> bytes:
    """Tiene la pieza donde Word guarda las macros, pero dentro solo hay texto."""
    entradas = docx_minimo()
    entradas["word/vbaProject.bin"] = "Prueba de Rewrif: aquí no hay ninguna macro.".encode()
    reemplazar(entradas, "[Content_Types].xml", b"</Types>",
               b'<Override PartName="/word/vbaProject.bin" '
               b'ContentType="application/vnd.ms-office.vbaProject"/></Types>')
    reemplazar(entradas, "word/_rels/document.xml.rels", b"</Relationships>",
               b'<Relationship Id="rIdMacro" Type="http://schemas.microsoft.com/office/2006/'
               b'relationships/vbaProject" Target="vbaProject.bin"/></Relationships>')
    return empaquetar(entradas)


# ---------------------------------------------------------------------------
# Respuestas esperadas
# ---------------------------------------------------------------------------


def respuesta(bloques: list[Bloque], historias: list[str], **extra: Any) -> dict[str, Any]:
    """Lo que Rewrif debe reconocer en un documento válido."""
    en_documento = [b.texto for b in bloques if b.tipo == "referencia"]
    return {
        "resultado": "formatear",
        "historias": historias,
        "titulos": [{"nivel": b.nivel, "texto": b.texto} for b in bloques if b.tipo == "titulo"],
        "parrafos": sum(b.tipo in ("parrafo", "trampa") for b in bloques),
        "titulo_referencias": next(b.texto for b in bloques if b.tipo == "cabecera_referencias"),
        # REFERENCIAS está ordenada a mano: filtrar esa lista conserva el orden correcto
        "referencias_ordenadas": [sin_marcas(r) for r in REFERENCIAS if r in en_documento],
        **extra,
    }


def rechazo(motivo: str, historias: list[str], **extra: Any) -> dict[str, Any]:
    return {"resultado": "rechazar", "motivo": motivo, "historias": historias, **extra}


def main() -> None:
    corpus: dict[str, tuple[bytes, dict[str, Any]]] = {
        "docx/01-ideal.docx": (
            docx_01_ideal(),
            respuesta(BLOQUES_01, ["HU-04", "HU-06", "HU-07"], ya_cumple_apa=True)),
        "docx/02-formato-desordenado.docx": (
            docx_02_desordenado(), respuesta(BLOQUES_02, ["HU-04", "HU-07"])),
        "docx/03-cinco-niveles.docx": (
            docx_03_cinco_niveles(), respuesta(BLOQUES_03, ["HU-06"])),
        "docx/04-titulos-sin-estilos.docx": (
            docx_04_titulos_falsos(),
            respuesta(BLOQUES_04, ["HU-06"],
                      no_son_titulos=[b.texto for b in BLOQUES_04 if b.tipo == "trampa"])),
        "docx/05-referencias-desordenadas.docx": (
            docx_05_referencias(), respuesta(BLOQUES_05, ["HU-07"])),
        "docx/06-tabla-imagen-lista.docx": (
            docx_06_tabla_e_imagen(),
            respuesta(BLOQUES_06, ["HU-04"], tablas=[TABLA_06], imagenes=1, lista=LISTA_06)),
        "pdf/07-simple.pdf": (pdf_07_simple(), respuesta(BLOQUES_07, ["HU-10"])),
        "pdf/08-dos-columnas.pdf": (
            pdf_08_dos_columnas(),
            respuesta(BLOQUES_08, ["HU-10"], titulo_documento=TITULO_08,
                      no_es_contenido=[ENCABEZADO_08])),
        "pdf/09-escaneado.pdf": (pdf_09_escaneado(), rechazo("pdf_escaneado", ["HU-10"])),
        "seguridad/extension-falsa.docx": (
            seg_extension_falsa(), rechazo("tipo_no_permitido", ["HU-02"], codigo_http=415)),
        "seguridad/zip-bomb.docx": (seg_zip_bomb(), rechazo("compresion_excesiva", ["HU-02"])),
        "seguridad/xxe.docx": (seg_xxe(), rechazo("xml_con_dtd", ["HU-02"])),
        "seguridad/macros.docx": (seg_macros(), rechazo("contiene_macros", ["HU-02"])),
    }
    for nombre, (datos, _) in corpus.items():
        destino = AQUI / nombre
        destino.parent.mkdir(exist_ok=True)
        destino.write_bytes(datos)
        print(f"{len(datos) / 1024:8.1f} KB  {nombre}")

    esperado = {nombre: respuesta_ for nombre, (_, respuesta_) in corpus.items()}
    with (AQUI / "esperado.json").open("w", encoding="utf-8", newline="\n") as archivo:
        json.dump(esperado, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")


if __name__ == "__main__":
    main()
