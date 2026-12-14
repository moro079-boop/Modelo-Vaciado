#!/usr/bin/env python3
"""Arma presentaciones con la plantilla corporativa (PPT_Template_TX_Junio2023_ESP).

Lee una especificación (JSON o lista de Python) y escribe un .pptx con los diseños de la plantilla: portada,
agenda, secciones, texto con imagen o gráfico, tarjetas, tablas, indicadores, figuras y cierre. La plantilla
trae sus propias diapositivas de ejemplo; se retiran y sólo quedan las del contenido.

    python construir_presentacion.py especificacion.json salida.pptx

Especificación (ver SKILL.md): {"titulo": ..., "autor": ..., "fecha": ..., "diapositivas": [{"tipo": ...}, ...]}.
Tipos: portada, agenda, seccion, enunciado, texto_imagen, texto_grafico, tarjetas, tabla, indicadores,
figura, cierre, linea_tiempo, fotos, proceso, comparacion, ecuaciones. Cada diapositiva admite "notas" (texto del orador).
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Cm, Pt

PLANTILLA = Path(__file__).parent / "plantilla" / "plantilla-presentacion.pptx"

ROJO = RGBColor(0xFF, 0x33, 0x00)       # títulos y acentos (255-51-0)
GRIS = RGBColor(0x66, 0x66, 0x66)       # texto principal (102-102-102)
TEXTO = RGBColor(0x5F, 0x5F, 0x5F)
NARANJA = RGBColor(0xFF, 0x99, 0x00)    # 255-153-0
PETROLEO = RGBColor(0x01, 0x68, 0x8A)
VERDE = RGBColor(0x00, 0xB3, 0x51)
AZUL = RGBColor(0x00, 0x33, 0x66)
GRIS_CLARO = RGBColor(0xF2, 0xF2, 0xF2)
GRIS_ENCAB = RGBColor(0xD4, 0xD4, 0xD4)
PALETA = [NARANJA, GRIS, PETROLEO, VERDE, AZUL, ROJO]

# Límites de contenido por densidad: (viñetas por diapositiva, palabras por viñeta)
DENSIDAD = {"baja": (3, 12), "media": (5, 18), "alta": (7, 26)}

# Área libre bajo el título (cm) en los diseños de «sólo título»
X0, Y0, ANCHO, ALTO = 2.4, 4.6, 29.2, 12.2


# --------------------------------------------------------------------------- utilidades
def _layout(prs, nombre: str):
    for lay in prs.slide_layouts:
        if lay.name == nombre:
            return lay
    raise KeyError(f"La plantilla no tiene el diseño «{nombre}»")


def _quitar_diapositivas(prs) -> None:
    ids = prs.slides._sldIdLst
    for sld in list(ids):
        prs.part.drop_rel(sld.rId)
        ids.remove(sld)


def _runs(par, texto: str, size=None, color=None, bold=None) -> None:
    for trozo in re.split(r"(\*\*.+?\*\*)", texto):
        if not trozo:
            continue
        negrita = trozo.startswith("**")
        r = par.add_run()
        r.text = trozo[2:-2] if negrita else trozo
        if negrita or bold:
            r.font.bold = True
        if size:
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color


def _vineta(par, nivel: int) -> None:
    """Viñeta explícita (los marcadores de texto libre de la plantilla no la traen)."""
    from pptx.oxml.ns import qn
    pPr = par._p.get_or_add_pPr()
    pPr.set("marL", str(285750 + 285750 * nivel)); pPr.set("indent", "-285750")
    for t in ("a:buNone", "a:buChar", "a:buFont"):
        for e in pPr.findall(qn(t)):
            pPr.remove(e)
    bf = pPr.makeelement(qn("a:buFont"), {"typeface": "Arial"}); pPr.append(bf)
    bc = pPr.makeelement(qn("a:buChar"), {"char": "•" if nivel == 0 else "–"}); pPr.append(bc)


def _texto(ph, lineas, size=None, color=None, vinetas=False) -> None:
    """Llena un marcador con párrafos (str) o sublistas (nivel 1)."""
    tf = ph.text_frame
    tf.clear()
    primero = True
    for item in lineas if isinstance(lineas, (list, tuple)) else [lineas]:
        sub = item if isinstance(item, (list, tuple)) else [item]
        nivel = 1 if isinstance(item, (list, tuple)) else 0
        for t in sub:
            par = tf.paragraphs[0] if primero else tf.add_paragraph()
            primero = False
            if vinetas:
                _vineta(par, nivel)
                par.space_after = Pt(6)
            else:
                par.level = nivel
            tam = size if nivel == 0 else (size - 2 if size else None)
            _runs(par, str(t), size=tam, color=color)


def _borrar(ph) -> None:
    ph._element.getparent().remove(ph._element)


def _quitar_vacios(slide) -> None:
    """Retira los marcadores que quedaron sin contenido (no se ven al presentar, pero ensucian la edición)."""
    for ph in list(slide.placeholders):
        t = str(ph.placeholder_format.type)
        if "PICTURE" in t or "OBJECT" in t:
            if "PICTURE" in t and getattr(ph, "image", None) is None and not ph._element.xpath(".//a:blip"):
                _borrar(ph)
        elif ph.has_text_frame and not ph.text_frame.text.strip():
            _borrar(ph)


def _pies(prs, slide, layout, pie: str, fecha: str) -> None:
    """Copia al diapositiva los marcadores de fecha, pie y número del diseño."""
    for ph in layout.placeholders:
        t = str(ph.placeholder_format.type)
        if not any(k in t for k in ("DATE", "FOOTER", "SLIDE_NUMBER")):
            continue
        el = copy.deepcopy(ph._element)
        slide.shapes._spTree.append(el)
        if "FOOTER" in t:
            for tx in el.xpath(".//a:t"):
                tx.text = pie
        elif "DATE" in t:
            for f in el.xpath(".//a:fld"):
                f.getparent().remove(f)
            ps = el.xpath(".//a:p")[0]
            from pptx.oxml.ns import qn
            r = ps.makeelement(qn("a:r"), {})
            tt = r.makeelement(qn("a:t"), {}); tt.text = fecha; r.append(tt)
            ps.insert(0, r)


def _nueva(prs, nombre: str, spec, ctx):
    lay = _layout(prs, nombre)
    s = prs.slides.add_slide(lay)
    _pies(prs, s, lay, ctx["pie"], ctx["fecha"])
    if spec.get("notas"):
        s.notes_slide.notes_text_frame.text = spec["notas"]
    return s


def _ph(slide, idx):
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == idx:
            return ph
    raise KeyError(f"Falta el marcador {idx}")


def _titulo(slide, texto, idx=0):
    ph = _ph(slide, idx)
    ph.text_frame.text = texto
    if len(texto) > 70:
        for p in ph.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(24)


def _tam_grande(texto: str, base=54) -> int:
    n = len(texto)
    return base if n <= 40 else 44 if n <= 60 else 36 if n <= 90 else 30


def _caja(slide, x, y, w, h, lineas, size=14, color=TEXTO, bold=False, align=None, ancla=None):
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if ancla:
        tf.vertical_anchor = ancla
    primero = True
    for t in lineas if isinstance(lineas, (list, tuple)) else [lineas]:
        par = tf.paragraphs[0] if primero else tf.add_paragraph()
        primero = False
        if align:
            par.alignment = align
        _runs(par, str(t), size=size, color=color, bold=bold)
        par.font.name = "Arial"
    return tb


# --------------------------------------------------------------------------- tipos de diapositiva
def portada(prs, d, ctx):
    s = _nueva(prs, "Title" if d.get("fondo", True) else "Title2", d, ctx)
    ph = _ph(s, 13)
    tf = ph.text_frame; tf.clear()
    par = tf.paragraphs[0]
    r = par.add_run(); r.text = d["titulo"]; r.font.size = Pt(_tam_grande(d["titulo"]))
    sub = [x for x in (d.get("subtitulo"), " · ".join(x for x in (ctx["autor"], ctx["fecha"]) if x)) if x]
    for t in sub:
        p2 = tf.add_paragraph()
        r2 = p2.add_run(); r2.text = t; r2.font.size = Pt(20); r2.font.bold = False
        r2.font.color.rgb = GRIS
    return s


def agenda(prs, d, ctx):
    s = _nueva(prs, "Agenda", d, ctx)
    _titulo(s, d.get("titulo", "Contenido"))
    items = d["items"][:5]
    for i in range(5):
        num, txt = _ph(s, 17 + i), _ph(s, 22 + i)
        if i < len(items):
            num.text_frame.text = f"{i + 1:02d}."
            txt.text_frame.text = items[i]
        else:
            _borrar(num); _borrar(txt)
    return s


def seccion(prs, d, ctx):
    if d.get("imagen"):
        s = _nueva(prs, "Divider + Picture. Option 1", d, ctx)
        _titulo(s, d["titulo"])
        _ph(s, 15).insert_picture(d["imagen"])
    else:
        s = _nueva(prs, "Big Statement white", d, ctx)
        _ph(s, 13).text_frame.text = d["titulo"]
        if d.get("numero"):                       # número grande y filete sobre el título
            _caja(s, 2.4, 3.6, 8, 2.6, str(d["numero"]), size=72, color=NARANJA, bold=True)
            b = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(2.4), Cm(6.4), Cm(6), Cm(0.12))
            b.fill.solid(); b.fill.fore_color.rgb = NARANJA; b.line.fill.background()
        if d.get("descripcion"):                  # una línea de qué trae la sección, bajo el título
            _caja(s, 2.4, 11.4, 24, 2.4, d["descripcion"], size=18, color=GRIS)
    return s


def enunciado(prs, d, ctx):
    if d.get("imagen"):
        s = _nueva(prs, "Big Statement Picture", d, ctx)
        _ph(s, 17).insert_picture(d["imagen"])
    else:
        s = _nueva(prs, "Big Statement white", d, ctx)
    ph = _ph(s, 13)
    ph.text_frame.text = d["texto"]
    if len(d["texto"]) > 110:
        for r in ph.text_frame.paragraphs[0].runs:
            r.font.size = Pt(30)
    return s


def texto_imagen(prs, d, ctx):
    s = _nueva(prs, "Title + Bullet + Picture", d, ctx)
    _titulo(s, d["titulo"])
    _ph(s, 20).text_frame.text = d.get("subtitulo", "")
    _texto(_ph(s, 31), d["puntos"], size=d.get("tamano", 16), vinetas=True)
    marco = _ph(s, 15)
    if d.get("ajuste", "contener") == "cubrir":          # fotografías: llenan el marco y se recortan
        marco.insert_picture(d["imagen"])
    else:                                                # figuras y gráficos: se ven completos
        x, y, w, h = (marco.left / 360000, marco.top / 360000, marco.width / 360000, marco.height / 360000)
        _borrar(marco)
        _imagen_ajustada(s, d["imagen"], x, y, w, h)
    return s


def _grafico(slide, g, x=14.6, y=4.6, w=17.6, h=11.8):
    datos = CategoryChartData()
    datos.categories = g["categorias"]
    for nombre, valores in g["series"].items():
        datos.add_series(nombre, valores)
    tipo = {"barras": XL_CHART_TYPE.COLUMN_CLUSTERED, "barras_h": XL_CHART_TYPE.BAR_CLUSTERED,
            "lineas": XL_CHART_TYPE.LINE_MARKERS, "pastel": XL_CHART_TYPE.PIE,
            "apiladas": XL_CHART_TYPE.COLUMN_STACKED}[g.get("tipo", "barras")]
    ch = slide.shapes.add_chart(tipo, Cm(x), Cm(y), Cm(w), Cm(h), datos).chart
    ch.font.size = Pt(12); ch.font.name = "Arial"; ch.font.color.rgb = TEXTO
    ch.has_legend = len(g["series"]) > 1 or g.get("tipo") == "pastel"
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
    if g.get("titulo"):
        ch.has_title = True; ch.chart_title.text_frame.text = g["titulo"]
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
    else:
        ch.has_title = False
    if g.get("tipo") == "pastel":
        for i, pt in enumerate(ch.plots[0].series[0].points):
            pt.format.fill.solid(); pt.format.fill.fore_color.rgb = PALETA[i % len(PALETA)]
        ch.plots[0].has_data_labels = True
        ch.plots[0].data_labels.font.size = Pt(12)
    else:
        for i, ser in enumerate(ch.plots[0].series):
            c = PALETA[i % len(PALETA)]
            if g.get("tipo") == "lineas":
                ser.format.line.color.rgb = c; ser.format.line.width = Pt(2.5); ser.smooth = False
                ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = c
            else:
                ser.format.fill.solid(); ser.format.fill.fore_color.rgb = c
        va = ch.value_axis
        va.minimum_scale = 0                      # las barras parten de cero: no exagerar diferencias
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9)
        va.format.line.fill.background()
        if g.get("eje_y"):
            va.has_title = True; va.axis_title.text_frame.text = g["eje_y"]
            va.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
        if g.get("eje_x"):
            ca = ch.category_axis; ca.has_title = True; ca.axis_title.text_frame.text = g["eje_x"]
            ca.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    return ch


def texto_grafico(prs, d, ctx):
    s = _nueva(prs, "Title + Text + Object 1", d, ctx)
    _titulo(s, d["titulo"])
    _ph(s, 20).text_frame.text = d.get("subtitulo", "")
    _texto(_ph(s, 32), d["puntos"], size=d.get("tamano", 16), vinetas=True)
    if d.get("grafico"):
        _grafico(s, d["grafico"])
    elif d.get("imagen"):
        _imagen_ajustada(s, d["imagen"], 14.6, 4.6, 17.6, 11.8)
    return s


def _imagen_ajustada(slide, ruta, x, y, w, h):
    from PIL import Image
    iw, ih = Image.open(ruta).size
    esc = min(w / iw, h / ih)
    pw, ph_ = iw * esc, ih * esc
    return slide.shapes.add_picture(str(ruta), Cm(x + (w - pw) / 2), Cm(y + (h - ph_) / 2), Cm(pw), Cm(ph_))


def tarjetas(prs, d, ctx):
    items = d["items"][:4]
    imgs = d.get("imagenes")
    if imgs and len(items) in (2, 3):
        s = _nueva(prs, "Double Highlight" if len(items) == 2 else "3 Highlight + 3 Pictures", d, ctx)
        _titulo(s, d["titulo"])
        mapa = ({15: 0, 16: 1}, [(17, 20, 1), (18, 21, 19)]) if len(items) == 2 else \
               ({15: 0, 21: 1, 25: 2}, [(17, 20, 1), (22, 24, 23), (26, 28, 27)])
        for ph_idx, k in mapa[0].items():
            _ph(s, ph_idx).insert_picture(imgs[k])
        for k, (n, t, c) in enumerate(mapa[1]):
            _ph(s, n).text_frame.text = f"{k + 1:02d}."
            _ph(s, t).text_frame.text = items[k][0]
            _ph(s, c).text_frame.text = items[k][1]
        return s
    s = _nueva(prs, "Icons", d, ctx)
    _titulo(s, d["titulo"])
    n = len(items)
    hueco = 1.2
    w = (ANCHO - hueco * (n - 1)) / n
    for i, (t, texto) in enumerate(items):
        x = X0 + i * (w + hueco)
        barra = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(5.2), Cm(w), Cm(0.12))
        barra.fill.solid(); barra.fill.fore_color.rgb = NARANJA; barra.line.fill.background()
        _caja(s, x, 5.8, w, 1.8, f"{i + 1:02d}.", size=32, color=ROJO, bold=True)
        _caja(s, x, 8.0, w, 1.6, t, size=18, color=GRIS, bold=True)
        _caja(s, x, 9.9, w, 6.0, texto, size=d.get("tamano", 14), color=TEXTO)
    return s


def tabla(prs, d, ctx):
    s = _nueva(prs, "Icons", d, ctx)
    _titulo(s, d["titulo"])
    enc, filas = d["encabezados"], d["filas"]
    n, m = len(enc), len(filas)
    alto = min(0.95 * (m + 1), ALTO - 1.2)
    gf = s.shapes.add_table(m + 1, n, Cm(X0), Cm(Y0), Cm(ANCHO), Cm(alto))
    t = gf.table
    tblPr = gf._element.xpath(".//a:tblPr")[0]
    for a in ("bandRow", "firstRow"):
        tblPr.set(a, "0")
    anchos = d.get("anchos")
    for j in range(n):
        t.columns[j].width = Cm(ANCHO * (anchos[j] / sum(anchos) if anchos else 1 / n))
    tam = d.get("tamano", 14 if m <= 6 else 12)
    for i in range(m + 1):
        for j in range(n):
            c = t.cell(i, j)
            c.fill.solid(); c.fill.fore_color.rgb = GRIS_ENCAB if i == 0 else GRIS_CLARO
            c.margin_left = c.margin_right = Cm(0.25); c.margin_top = c.margin_bottom = Cm(0.12)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame; tf.word_wrap = True
            par = tf.paragraphs[0]
            _runs(par, str(enc[j] if i == 0 else filas[i - 1][j]), size=tam,
                  color=GRIS if i == 0 else TEXTO, bold=(i == 0 or j == 0))
    return s


def indicadores(prs, d, ctx):
    s = _nueva(prs, "Icons", d, ctx)
    _titulo(s, d["titulo"])
    items = d["items"][:4]
    n = len(items)
    hueco = 1.0
    w = (ANCHO - hueco * (n - 1)) / n
    for i, (valor, etiqueta) in enumerate(items):
        x = X0 + i * (w + hueco)
        card = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(5.4), Cm(w), Cm(7.0))
        card.fill.solid(); card.fill.fore_color.rgb = GRIS_CLARO; card.line.fill.background()
        linea = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(5.4), Cm(w), Cm(0.12))
        linea.fill.solid(); linea.fill.fore_color.rgb = NARANJA; linea.line.fill.background()
        tam = 48 if len(str(valor)) <= 8 else 36 if len(str(valor)) <= 12 else 28
        _caja(s, x + 0.5, 6.2, w - 1.0, 2.8, str(valor), size=tam, color=ROJO, bold=True, ancla=MSO_ANCHOR.MIDDLE)
        _caja(s, x + 0.5, 9.4, w - 1.0, 2.6, etiqueta, size=14, color=TEXTO)
    if d.get("nota"):
        _caja(s, X0, 13.4, ANCHO, 2.5, d["nota"], size=14, color=TEXTO)
    return s


def figura(prs, d, ctx):
    s = _nueva(prs, "Icons", d, ctx)
    _titulo(s, d["titulo"])
    pie_h = 1.2 if d.get("pie") else 0
    _imagen_ajustada(s, d["imagen"], X0, Y0, ANCHO, ALTO - pie_h - 0.4)
    if d.get("pie"):
        _caja(s, X0, Y0 + ALTO - pie_h, ANCHO, pie_h, d["pie"], size=12, color=GRIS, align=PP_ALIGN.CENTER)
    return s


def cierre(prs, d, ctx):
    s = _nueva(prs, "Back Cover 1", d, ctx)
    _ph(s, 13).text_frame.text = d.get("texto", "¡Gracias!")
    _ph(s, 20).text_frame.text = d.get("contacto", "")
    return s


def linea_tiempo(prs, d, ctx):
    """Hitos sobre una línea horizontal, alternando arriba y abajo. items: [fecha, título, texto]."""
    s = _nueva(prs, "Icons", d, ctx)
    _titulo(s, d["titulo"])
    items = d["items"][:7]
    n = len(items)
    paso = ANCHO / n
    ym = 10.7
    lin = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(X0), Cm(ym - 0.05), Cm(ANCHO), Cm(0.1))
    lin.fill.solid(); lin.fill.fore_color.rgb = GRIS_ENCAB; lin.line.fill.background()
    ancho_c = min(paso * 1.6, 9.0)
    for i, it in enumerate(items):
        fecha, tit, txt = it
        cx = X0 + paso * (i + 0.5)
        arriba = i % 2 == 0
        x = min(max(cx - ancho_c / 2, X0), X0 + ANCHO - ancho_c)
        y = 5.0 if arriba else ym + 1.4
        h = 4.4
        con = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(cx - 0.03), Cm(y + h if arriba else ym), Cm(0.06),
                                 Cm(ym - (y + h) if arriba else 1.4))
        con.fill.solid(); con.fill.fore_color.rgb = GRIS_ENCAB; con.line.fill.background()
        pto = s.shapes.add_shape(MSO_SHAPE.OVAL, Cm(cx - 0.3), Cm(ym - 0.3), Cm(0.6), Cm(0.6))
        pto.fill.solid(); pto.fill.fore_color.rgb = ROJO if i == n - 1 or d.get("resaltar") == i else NARANJA
        pto.line.color.rgb = RGBColor(255, 255, 255); pto.line.width = Pt(1.5)
        card = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(ancho_c), Cm(h))
        card.fill.solid(); card.fill.fore_color.rgb = GRIS_CLARO; card.line.fill.background()
        _caja(s, x + 0.35, y + 0.3, ancho_c - 0.7, 0.8, fecha, size=13, color=ROJO, bold=True)
        _caja(s, x + 0.35, y + 1.1, ancho_c - 0.7, 1.2, tit, size=13, color=GRIS, bold=True)
        _caja(s, x + 0.35, y + 2.2 if len(tit) < 30 else y + 2.6, ancho_c - 0.7, h - 2.4, txt, size=12, color=TEXTO)
    if d.get("nota"):
        _caja(s, X0, 16.9, ANCHO, 0.7, d["nota"], size=11, color=GRIS)
    return s


def _marco_foto(slide, x, y, w, h, marco):
    """Foto si hay ruta; si no, un recuadro punteado que dice qué foto colocar."""
    ruta = marco.get("imagen")
    if ruta and Path(ruta).exists():
        _imagen_ajustada(slide, ruta, x, y, w, h)
    else:
        r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(y), Cm(w), Cm(h))
        r.fill.solid(); r.fill.fore_color.rgb = GRIS_CLARO
        r.line.color.rgb = GRIS; r.line.width = Pt(1.25)
        from pptx.enum.dml import MSO_LINE
        r.line.dash_style = MSO_LINE.DASH
        _caja(slide, x + 0.4, y + h / 2 - 1.3, w - 0.8, 0.9, "ESPACIO PARA FOTO", size=14, color=GRIS, bold=True,
              align=PP_ALIGN.CENTER)
        _caja(slide, x + 0.6, y + h / 2 - 0.2, w - 1.2, h / 2 - 0.4, marco.get("indicacion", ""), size=11,
              color=GRIS, align=PP_ALIGN.CENTER)
    if marco.get("pie"):
        _caja(slide, x, y + h + 0.25, w, 1.4, marco["pie"], size=12, color=GRIS, align=PP_ALIGN.CENTER)


def fotos(prs, d, ctx):
    """Dos a cuatro marcos de foto con pie; opcionalmente una columna de viñetas a la izquierda.
    marcos: [{"imagen": ruta|None, "pie": ..., "indicacion": qué foto colocar}]."""
    s = _nueva(prs, "Icons", d, ctx)
    _titulo(s, d["titulo"])
    marcos = d["marcos"][:4]
    x0, ancho = X0, ANCHO
    if d.get("puntos"):
        tb = s.shapes.add_textbox(Cm(X0), Cm(5.0), Cm(8.6), Cm(11))
        tf = tb.text_frame; tf.word_wrap = True
        for i, p in enumerate(d["puntos"]):
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            _vineta(par, 0); par.space_after = Pt(6)
            _runs(par, p, size=d.get("tamano", 14), color=TEXTO)
        x0, ancho = X0 + 9.6, ANCHO - 9.6
    n = len(marcos)
    hueco = 0.8
    w = (ancho - hueco * (n - 1)) / n
    h = d.get("alto", min(9.6, w * 0.8))              # alto del marco (cm); subirlo con fotos verticales
    for i, m in enumerate(marcos):
        _marco_foto(s, x0 + i * (w + hueco), 5.0, w, h, m)
    if d.get("nota"):
        _caja(s, X0, 16.3, ANCHO, 1.0, d["nota"], size=11, color=GRIS)
    return s


def proceso(prs, d, ctx):
    """Tres a cinco pasos en chevrones con un texto bajo cada uno. pasos: [título, texto]."""
    s = _nueva(prs, "Icons", d, ctx)
    _titulo(s, d["titulo"])
    pasos = d["pasos"][:5]
    n = len(pasos)
    solape = 0.5
    w = (ANCHO + solape * (n - 1)) / n
    for i, (tit, txt) in enumerate(pasos):
        x = X0 + i * (w - solape)
        forma = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
        ch = s.shapes.add_shape(forma, Cm(x), Cm(5.6), Cm(w), Cm(2.8))
        ch.fill.solid(); ch.fill.fore_color.rgb = PALETA[(i if d.get("colores") else 0) % len(PALETA)] if d.get("colores") else (NARANJA if i % 2 == 0 else ROJO)
        ch.line.fill.background()
        tf = ch.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        m = 0.9 if n <= 4 else 0.55
        tf.margin_left = Cm(m if i else 0.3); tf.margin_right = Cm(m)
        par = tf.paragraphs[0]; par.alignment = PP_ALIGN.CENTER
        _runs(par, tit, size=14 if n <= 4 else 12, color=RGBColor(255, 255, 255), bold=True)
        _caja(s, x + (0.9 if i else 0.2), 9.0, w - 1.8, 6.6, txt, size=d.get("tamano", 13), color=TEXTO)
    if d.get("nota"):
        _caja(s, X0, 16.0, ANCHO, 1.2, d["nota"], size=12, color=GRIS)
    return s


def comparacion(prs, d, ctx):
    """Dos columnas con encabezado de color. izquierda/derecha: {titulo, puntos}."""
    s = _nueva(prs, "Icons", d, ctx)
    _titulo(s, d["titulo"])
    hueco = 1.2
    w = (ANCHO - hueco) / 2
    for k, (lado, color) in enumerate((("izquierda", GRIS), ("derecha", ROJO))):
        c = d[lado]
        x = X0 + k * (w + hueco)
        cab = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(5.0), Cm(w), Cm(1.5))
        cab.fill.solid(); cab.fill.fore_color.rgb = color; cab.line.fill.background()
        tf = cab.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.margin_left = Cm(0.5)
        _runs(tf.paragraphs[0], c["titulo"], size=16, color=RGBColor(255, 255, 255), bold=True)
        cu = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(x), Cm(6.5), Cm(w), Cm(9.2))
        cu.fill.solid(); cu.fill.fore_color.rgb = GRIS_CLARO; cu.line.fill.background()
        tb = s.shapes.add_textbox(Cm(x + 0.6), Cm(7.0), Cm(w - 1.2), Cm(8.4))
        tf = tb.text_frame; tf.word_wrap = True
        for i, p in enumerate(c["puntos"]):
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            _vineta(par, 0); par.space_after = Pt(8)
            _runs(par, p, size=d.get("tamano", 14), color=TEXTO)
    if d.get("nota"):
        _caja(s, X0, 16.1, ANCHO, 1.2, d["nota"], size=12, color=GRIS)
    return s


def _imagen_ecuaciones(lineas, destino):
    """Dibuja ecuaciones con mathtext de matplotlib (sin LaTeX) y las guarda como PNG transparente.
    lineas: lista de cadenas LaTeX o de pares [cadena, tamaño]; cada una ocupa una línea centrada."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["mathtext.fontset"] = "stix"
    n = len(lineas)
    fig = plt.figure(figsize=(7.4, 0.95 * n + 0.3))
    fig.patch.set_alpha(0)
    for i, l in enumerate(lineas):
        tx, sz = (l, 22) if isinstance(l, str) else (l[0], l[1])
        fig.text(0.5, 1 - (i + 0.5) / n, f"${tx}$", ha="center", va="center", fontsize=sz, color="#333333")
    fig.savefig(destino, dpi=200, transparent=True, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def ecuaciones(prs, d, ctx):
    """Ecuaciones grandes arriba (de una a cuatro líneas en LaTeX de mathtext) y hasta tres viñetas debajo.
    Campos: titulo, subtitulo, ecuaciones (lista de cadenas o [cadena, tamaño]), puntos. Sin LaTeX instalado:
    usa el mathtext de matplotlib (fracciones \\dfrac, sub y superíndices, letras griegas; no admite \\tfrac)."""
    import tempfile
    ruta = Path(tempfile.mkdtemp()) / "ecuaciones.png"
    _imagen_ecuaciones(d["ecuaciones"], ruta)
    d2 = dict(d, imagen=str(ruta), tamano=d.get("tamano", 14))
    s = texto_imagen(prs, d2, ctx)
    pic = [sh for sh in s.shapes if sh.shape_type == 13][0]
    iw, ih = pic.image.size
    esc = min(29.0 / iw, 6.0 / ih)
    w, h = iw * esc, ih * esc
    pic.left, pic.top, pic.width, pic.height = Cm(2.4 + (29.0 - w) / 2), Cm(6.3 + (6.0 - h) / 2), Cm(w), Cm(h)
    sub, txt = _ph(s, 20), _ph(s, 31)
    sub.left, sub.top, sub.width, sub.height = Cm(2.4), Cm(4.2), Cm(29.0), Cm(1.6)
    txt.left, txt.top, txt.width, txt.height = Cm(2.4), Cm(12.9), Cm(29.0), Cm(4.7)
    return s


TIPOS = {f.__name__: f for f in (portada, agenda, seccion, enunciado, texto_imagen, texto_grafico,
                                  tarjetas, tabla, indicadores, figura, cierre,
                                  linea_tiempo, fotos, proceso, comparacion, ecuaciones)}


def comprobar(spec: dict) -> list[str]:
    """Avisos de densidad: viñetas o palabras de más según la densidad pedida."""
    maxv, maxp = DENSIDAD[spec.get("densidad", "media")]
    avisos = []
    for i, d in enumerate(spec["diapositivas"], 1):
        pts = d.get("puntos")
        if pts:
            if len(pts) > maxv:
                avisos.append(f"Diapositiva {i}: {len(pts)} viñetas (máximo {maxv} con densidad {spec.get('densidad', 'media')})")
            for p in pts:
                texto = p if isinstance(p, str) else " ".join(p)
                if len(texto.split()) > maxp:
                    avisos.append(f"Diapositiva {i}: viñeta de {len(texto.split())} palabras (máximo {maxp}): «{texto[:40]}…»")
    tipos = [d["tipo"] for d in spec["diapositivas"]]
    for i in range(2, len(tipos)):
        if tipos[i] == tipos[i - 1] == tipos[i - 2] and tipos[i] not in ("tabla", "seccion", "ecuaciones"):
            avisos.append(f"Diapositivas {i - 1} a {i + 1}: tres seguidas del tipo «{tipos[i]}»; variar el diseño")
    contenido = [t for t in tipos if t not in ("portada", "agenda", "seccion", "cierre")]
    for t in sorted(set(contenido)):
        if len(contenido) >= 10 and contenido.count(t) / len(contenido) > 0.3:
            avisos.append(f"El tipo «{t}» ocupa {contenido.count(t)} de {len(contenido)} diapositivas: la presentación puede sentirse repetitiva")
    for i, d in enumerate(spec["diapositivas"], 1):
        if d["tipo"] == "indicadores":
            for v, _ in d["items"]:
                if len(str(v)) > 8:
                    avisos.append(f"Diapositiva {i}: el valor «{v}» es largo y se parte en dos líneas; poner la unidad en la etiqueta")
        if d["tipo"] == "proceso" and any(len(p[0]) > 14 for p in d["pasos"]) and len(d["pasos"]) >= 5:
            avisos.append(f"Diapositiva {i}: con cinco pasos los títulos deben tener 14 caracteres o menos")
    return avisos


def construir(spec: dict, salida: str | Path, plantilla: str | Path | None = None) -> Path:
    prs = Presentation(str(plantilla or PLANTILLA))
    _quitar_diapositivas(prs)
    titulo = spec.get("titulo", "")
    ctx = {"pie": titulo.upper()[:60], "fecha": spec.get("fecha", ""), "autor": spec.get("autor", "")}
    for d in spec["diapositivas"]:
        if d["tipo"] not in TIPOS:
            raise ValueError(f"Tipo de diapositiva desconocido: {d['tipo']}")
        d = dict(d)
        if d["tipo"] == "portada":
            d.setdefault("titulo", titulo)
        s = TIPOS[d["tipo"]](prs, d, ctx)
        _quitar_vacios(s)
    prs.core_properties.title = titulo
    prs.core_properties.author = spec.get("autor", "")
    salida = Path(salida); salida.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(salida))
    return salida


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    especificacion = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for a in comprobar(especificacion):
        print("AVISO:", a)
    print(construir(especificacion, sys.argv[2]))
