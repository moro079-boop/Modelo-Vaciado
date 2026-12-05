"""Genera documentos de Word con la plantilla `plantilla-documento.docx`.

La plantilla sale del documento de integración de Fenix (v0.95): portada con tabla de datos, resumen,
contenido, secciones numeradas, tablas grises con borde blanco, figuras con pie y referencias. Este módulo
sólo escribe contenido; los estilos, la cabecera (logo y «Mes Año / Área»), el pie con número de página y
la numeración de viñetas viven en la plantilla.

Uso mínimo::

    from plantilla_word import Documento

    doc = Documento(fecha="Diciembre 2026", area="T&P Refractarios")
    doc.portada("Título del documento", "Versión v1.0",
                datos=[("Proyecto", "..."), ("Versión", "..."), ("Registró", "...")],
                resumen=["Primer párrafo del resumen.", "Segundo párrafo con **negritas**."])
    doc.contenido()
    doc.seccion("Objetivo y alcance")
    doc.subseccion("Objetivo general")
    doc.parrafo("Texto con **negritas**, *cursivas*, x_{sub} y 10^{-3}.")
    doc.lista(["Primero", "Segundo"])
    doc.tabla(["Etapa", "Pregunta"], [["1", "..."]], anchos=[2300, 7622], titulo="Las etapas del proyecto")
    doc.figura("figura.png", ancho_cm=15, pie="Ciclo térmico de una olla")
    doc.referencias(["Autor (año). Título. Editorial."])
    doc.guardar("salida.docx")

El índice es un campo de Word: al abrir el archivo, Word pide actualizar los campos (o «Actualizar campo»
sobre el índice) para llenar títulos y páginas. LibreOffice no lo llena al convertir a PDF.
"""
from __future__ import annotations

import copy
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

PLANTILLA = Path(__file__).with_name("plantilla-documento.docx")
ANCHO_TABLA = 9922                      # dxa: 21 cm menos márgenes de 2.0 y 1.5 cm
GRIS_ENCABEZADO = "D9D9D9"
GRIS_CELDA = "F2F2F2"
GRIS_ETIQUETA = "AEAAAA"

_MARCAS = re.compile(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\})")


def _sub(parent, tag, **attrs):
    el = OxmlElement(tag)
    for k, v in attrs.items():
        el.set(qn(k.replace("_", ":", 1)), str(v))
    parent.append(el)
    return el


class Documento:
    """Un documento con la plantilla. Numera secciones, tablas y figuras solo."""

    def __init__(self, fecha: str = "", area: str = "T&P Refractarios",
                 plantilla: str | Path | None = None, autor: str = ""):
        self.doc = Document(str(plantilla or PLANTILLA))
        self._n1 = self._n2 = self._ntabla = self._nfigura = 0
        self._cabecera(fecha, area)
        if autor:
            self.doc.core_properties.author = autor
            self.doc.core_properties.last_modified_by = autor

    # ------------------------------------------------------------------ cabecera
    def _cabecera(self, fecha: str, area: str) -> None:
        texto = " / ".join(x for x in (fecha, area) if x)
        for p in self.doc.sections[0].header.paragraphs:
            for r in p.runs:
                if "Refractarios" in r.text or "2026" in r.text or "T&P" in r.text:
                    r.text = ""
            if any(r._r.xpath(".//w:tab") for r in p.runs) or "Refractarios" in p.text or not p.text.strip():
                if p._p.xpath(".//w:drawing"):
                    nuevo = p.add_run()
                    nuevo._r.append(OxmlElement("w:tab"))
                    nuevo.add_text(texto)
                    nuevo.font.size = Pt(8)
                    break

    # ------------------------------------------------------------------ texto en línea
    def _runs(self, p, texto: str, **fmt) -> None:
        for trozo in _MARCAS.split(texto):
            if not trozo:
                continue
            if trozo.startswith("**"):
                r = p.add_run(trozo[2:-2]); r.bold = True
            elif trozo.startswith("*"):
                r = p.add_run(trozo[1:-1]); r.italic = True
            elif trozo.startswith("_{"):
                r = p.add_run(trozo[2:-1]); r.font.subscript = True
            elif trozo.startswith("^{"):
                r = p.add_run(trozo[2:-1]); r.font.superscript = True
            else:
                r = p.add_run(trozo)
            if fmt.get("size"):
                r.font.size = Pt(fmt["size"])
            if fmt.get("bold"):
                r.bold = True

    def _par(self, estilo=None, antes=None, despues=None, linea=None, **kw):
        p = self.doc.add_paragraph(style=estilo)
        pf = p.paragraph_format
        if antes is not None: pf.space_before = Pt(antes)
        if despues is not None: pf.space_after = Pt(despues)
        if linea:
            pPr = p._p.get_or_add_pPr()
            sp = pPr.find(qn("w:spacing"))
            if sp is None:
                sp = _sub(pPr, "w:spacing")
            sp.set(qn("w:line"), str(linea)); sp.set(qn("w:lineRule"), "atLeast")
        return p

    # ------------------------------------------------------------------ bloques
    def portada(self, titulo: str, version: str = "", datos=(), resumen=()) -> None:
        """Título (Arial, rojo), versión, tabla de datos y resumen."""
        p = self.doc.add_paragraph(titulo, style="Heading 1")
        p.paragraph_format.left_indent = Cm(0); p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(6)
        if version:
            self._par(despues=18).add_run(version)
        if datos:
            self._tabla_datos(datos)
        if resumen:
            h = self.doc.add_paragraph("Resumen", style="Heading 2")
            h.paragraph_format.space_before = Pt(10); h.paragraph_format.space_after = Pt(10)
            for t in resumen:
                self.parrafo(t)

    def contenido(self) -> None:
        """Página «Contenido» con el campo de índice (niveles 1 y 2)."""
        h = self.doc.add_paragraph("Contenido", style="Heading 2")
        h.paragraph_format.page_break_before = True
        h.paragraph_format.space_after = Pt(10)
        p = self.doc.add_paragraph()
        self._campo(p, 'TOC \\o "1-2" \\h \\z \\u', "Actualice el campo para ver el índice.")
        self._actualizar_campos()

    def seccion(self, titulo: str) -> None:
        """Título de nivel 1 («1.<tab>Título») en página nueva."""
        self._n1 += 1; self._n2 = 0
        p = self.doc.add_paragraph(style="Heading 1")
        p.paragraph_format.page_break_before = True
        p.paragraph_format.space_after = Pt(14)
        p.add_run(f"{self._n1}.\t{titulo}")

    def subseccion(self, titulo: str) -> None:
        """Título de nivel 2 («1.1 Título»)."""
        self._n2 += 1
        p = self.doc.add_paragraph(style="Heading 2")
        p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(10)
        p.add_run(f"{self._n1}.{self._n2} {titulo}")

    def parrafo(self, texto: str) -> None:
        """Cuerpo (Georgia 11). Marcas: **negrita**, *cursiva*, _{sub}, ^{sup}."""
        p = self._par(despues=12, linea=280)
        self._runs(p, texto)

    def nota(self, texto: str) -> None:
        """Nota breve (estilo «Notas al pie»)."""
        p = self._par("Notas al pie", despues=8)
        self._runs(p, texto)

    def lista(self, items, ordenada: bool = False) -> None:
        """Viñetas, o lista numerada que reinicia en 1."""
        num_id = self._nueva_numeracion() if ordenada else 2
        for it in items:
            p = self._par("List Paragraph", despues=5, linea=280)
            pPr = p._p.get_or_add_pPr()
            numPr = OxmlElement("w:numPr")
            _sub(numPr, "w:ilvl", w_val=0); _sub(numPr, "w:numId", w_val=num_id)
            pPr.insert(1, numPr)
            cs = pPr.find(qn("w:contextualSpacing"))
            if cs is None:
                cs = _sub(pPr, "w:contextualSpacing")
            cs.set(qn("w:val"), "0")
            self._runs(p, it)

    def tabla(self, encabezados, filas, anchos=None, titulo: str = "",
              etiquetas_en_negrita: bool = True, letra: float = 9) -> None:
        """Tabla gris de borde blanco, con título arriba («Tabla N. Título.»)."""
        self._ntabla += 1
        if titulo:
            c = self._par(antes=8, despues=4, linea=None)
            c.paragraph_format.keep_with_next = True
            r = c.add_run(f"Tabla {self._ntabla}. "); r.bold = True; r.font.size = Pt(9)
            r = c.add_run(titulo.rstrip(".") + "."); r.font.size = Pt(9)
        n = len(encabezados)
        anchos = anchos or [ANCHO_TABLA // n] * n
        t = self.doc.add_table(rows=1 + len(filas), cols=n)
        self._formato_tabla(t, anchos)
        for j, h in enumerate(encabezados):
            self._celda(t.rows[0].cells[j], h, GRIS_ENCABEZADO, True, anchos[j], letra, encabezado=True)
        t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for i, fila in enumerate(filas, 1):
            for j, v in enumerate(fila):
                self._celda(t.rows[i].cells[j], str(v), GRIS_CELDA,
                            etiquetas_en_negrita and j == 0, anchos[j], letra)
        for row in t.rows:
            row._tr.get_or_add_trPr().insert(0, OxmlElement("w:cantSplit"))
        self._par(despues=6)

    def figura(self, ruta: str | Path, ancho_cm: float = 15.0, pie: str = "") -> None:
        """Imagen centrada y pie «Figura N. Texto.» en cursiva gris."""
        self._nfigura += 1
        p = self._par(antes=3, despues=3)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(ruta), width=Cm(ancho_cm))
        c = self.doc.add_paragraph(style="Pie de figura")
        r = c.add_run(f"Figura {self._nfigura}."); r.bold = True
        c.add_run(" " + pie.rstrip(".") + ".")

    def ecuacion(self, omml_xml: str, numero: str = "") -> None:
        """Ecuación centrada, de un fragmento OMML (<m:oMath>…), con número opcional a la derecha."""
        from lxml import etree
        ns = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" ' \
             'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        om = etree.fromstring(omml_xml.replace("<m:oMath>", f"<m:oMath {ns}>", 1))
        p = self._par(despues=12)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p._p.append(om)
        if numero:
            p.add_run(f"\t({numero})")

    def referencias(self, items) -> None:
        """Sección final «Referencias» con una entrada por párrafo, sangría francesa."""
        self._n1 += 1
        h = self.doc.add_paragraph(style="Heading 1")
        h.paragraph_format.page_break_before = True
        h.paragraph_format.space_after = Pt(14)
        h.add_run(f"{self._n1}.\tReferencias")
        for it in items:
            p = self._par(despues=6, linea=260)
            p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1)
            self._runs(p, it)

    def salto_de_pagina(self) -> None:
        self.doc.add_page_break()

    def guardar(self, ruta: str | Path) -> Path:
        ruta = Path(ruta); ruta.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(ruta))
        return ruta

    # ------------------------------------------------------------------ internos
    def _formato_tabla(self, t, anchos) -> None:
        tbl = t._tbl; tblPr = tbl.tblPr
        for hijo in list(tblPr):
            if hijo.tag in (qn("w:tblStyle"), qn("w:tblW"), qn("w:tblBorders"), qn("w:tblLayout"),
                            qn("w:tblCellMar"), qn("w:tblLook")):
                tblPr.remove(hijo)
        _sub(tblPr, "w:tblStyle", w_val="TableGrid")
        _sub(tblPr, "w:tblW", w_w=sum(anchos), w_type="dxa")
        b = _sub(tblPr, "w:tblBorders")
        for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
            _sub(b, f"w:{lado}", w_val="nil")
        _sub(tblPr, "w:tblLayout", w_type="fixed")
        m = _sub(tblPr, "w:tblCellMar")
        for lado, v in (("top", 30), ("left", 85), ("bottom", 30), ("right", 85)):
            _sub(m, f"w:{lado}", w_w=v, w_type="dxa")
        _sub(tblPr, "w:tblLook", w_val="04A0", w_firstRow=1, w_lastRow=0, w_firstColumn=1,
             w_lastColumn=0, w_noHBand=0, w_noVBand=1)
        grid = tbl.tblGrid
        for g, w in zip(grid.findall(qn("w:gridCol")), anchos):
            g.set(qn("w:w"), str(w))

    def _celda(self, celda, texto, relleno, negrita, ancho, letra, encabezado=False) -> None:
        tcPr = celda._tc.get_or_add_tcPr()
        for hijo in list(tcPr):
            tcPr.remove(hijo)
        _sub(tcPr, "w:tcW", w_w=ancho, w_type="dxa")
        bd = _sub(tcPr, "w:tcBorders")
        for lado in ("top", "left", "bottom", "right"):
            _sub(bd, f"w:{lado}", w_val="single", w_sz=4, w_space=0, w_color="FFFFFF")
        _sub(tcPr, "w:shd", w_val="clear", w_color="auto", w_fill=relleno)
        _sub(tcPr, "w:vAlign", w_val="center")
        p = celda.paragraphs[0]
        p.style = self.doc.styles["Tabla"]
        if encabezado:
            p.paragraph_format.keep_with_next = True
        for k, parte in enumerate(str(texto).split("\n")):
            if k:
                p = celda.add_paragraph(style="Tabla")
            self._runs(p, parte, size=letra, bold=negrita)

    def _tabla_datos(self, datos) -> None:
        t = self.doc.add_table(rows=len(datos), cols=2)
        anchos = [1435, ANCHO_TABLA - 1435]
        self._formato_tabla(t, anchos)
        for i, (k, v) in enumerate(datos):
            self._celda(t.rows[i].cells[0], k, GRIS_ETIQUETA, True, anchos[0], 9)
            self._celda(t.rows[i].cells[1], v, GRIS_CELDA, False, anchos[1], 9)
        self._par(despues=6)

    def _campo(self, p, instruccion: str, marcador: str) -> None:
        def run(): return p.add_run()._r
        r = run(); _sub(r, "w:fldChar", w_fldCharType="begin", w_dirty="true")
        r = run(); it = _sub(r, "w:instrText"); it.text = f" {instruccion} "
        it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        r = run(); _sub(r, "w:fldChar", w_fldCharType="separate")
        p.add_run(marcador)
        r = run(); _sub(r, "w:fldChar", w_fldCharType="end")

    def _actualizar_campos(self) -> None:
        settings = self.doc.settings.element
        if settings.find(qn("w:updateFields")) is None:
            _sub(settings, "w:updateFields", w_val="true")

    def _nueva_numeracion(self) -> int:
        """Nuevo w:num (decimal) que reinicia en 1."""
        numbering = self.doc.part.numbering_part.element
        abstracto = None
        for a in numbering.findall(qn("w:abstractNum")):
            lvl = a.find(qn("w:lvl"))
            fmt = lvl.find(qn("w:numFmt")).get(qn("w:val")) if lvl is not None else ""
            if fmt == "decimal":
                abstracto = a.get(qn("w:abstractNumId")); break
        ids = [int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num"))]
        nuevo = max(ids + [100]) + 1
        num = OxmlElement("w:num"); num.set(qn("w:numId"), str(nuevo))
        _sub(num, "w:abstractNumId", w_val=abstracto)
        ov = _sub(num, "w:lvlOverride", w_ilvl=0)
        _sub(ov, "w:startOverride", w_val=1)
        numbering.append(num)
        return nuevo
