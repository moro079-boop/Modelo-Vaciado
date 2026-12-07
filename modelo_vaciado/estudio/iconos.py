"""Iconos de la interfaz «Estudio», dibujados con Qt en trazo fino (sin imágenes externas) y teñidos con el tema activo.

Cada icono se dibuja en una rejilla de 64 × 64 y se entrega en 20, 32 y 64 px. ``reloj`` es el icono de TapFlow con la misma
geometría que ``herramientas/iconos.py``: sólo cambian sus colores, que siguen al tema.
"""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QPolygonF

from ..interfaz import tema


def _pluma(p: QPainter, color: str, ancho: float = 4.0):
    p.setPen(QPen(QColor(color), ancho, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    p.setBrush(Qt.BrushStyle.NoBrush)


def _relleno(p: QPainter, color: str):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))


def _poli(*puntos):
    return QPolygonF([QPointF(x, y) for x, y in puntos])


# -- figuras (t: color del trazo, a: color de acento, m: color del acero) -------------------------------------------------------
def abrir(p, t, a, m):
    _pluma(p, t)
    p.drawPolyline(_poli((8, 50), (8, 16), (24, 16), (30, 22), (52, 22), (52, 30)))
    _pluma(p, a)
    p.drawPolygon(_poli((8, 50), (16, 30), (58, 30), (50, 50)))


def guardar(p, t, a, m):
    _pluma(p, t)
    p.drawRoundedRect(QRectF(10, 10, 44, 44), 4, 4)
    p.drawRect(QRectF(20, 10, 22, 14))
    _pluma(p, a)
    p.drawRect(QRectF(18, 34, 28, 20))


def _hoja(p, t):
    _pluma(p, t)
    p.drawPolyline(_poli((40, 8), (14, 8), (14, 56), (50, 56), (50, 18), (40, 8), (40, 18), (50, 18)))


def excel(p, t, a, m):
    _hoja(p, t)
    _pluma(p, a, 3)
    for y in (28, 37, 46):
        p.drawLine(QPointF(20, y), QPointF(44, y))
    p.drawLine(QPointF(30, 24), QPointF(30, 50))


def pdf(p, t, a, m):
    _hoja(p, t)
    _pluma(p, a, 4)
    p.drawPolyline(_poli((22, 48), (22, 30), (30, 30), (32, 34), (30, 38), (22, 38)))
    p.drawLine(QPointF(38, 30), QPointF(38, 48))


def csv(p, t, a, m):
    _hoja(p, t)
    _pluma(p, a, 3)
    for y in (28, 35, 42, 49):
        p.drawLine(QPointF(20, y), QPointF(26, y))
        p.drawLine(QPointF(31, y), QPointF(44, y))


def calcular(p, t, a, m):
    _relleno(p, a)
    p.drawPolygon(_poli((18, 10), (54, 32), (18, 54)))


def restablecer(p, t, a, m):
    _pluma(p, t)
    camino = QPainterPath(QPointF(48, 22))
    camino.arcTo(QRectF(12, 12, 40, 40), 30, 300)
    p.drawPath(camino)
    _pluma(p, a)
    p.drawPolyline(_poli((50, 8), (50, 22), (36, 22)))


def copiar(p, t, a, m):
    _pluma(p, t)
    p.drawRoundedRect(QRectF(10, 10, 30, 34), 3, 3)
    _pluma(p, a)
    p.drawRoundedRect(QRectF(24, 22, 30, 34), 3, 3)


def horno(p, t, a, m):
    _relleno(p, m)
    camino = QPainterPath(QPointF(12, 34))
    camino.lineTo(52, 34)
    camino.quadTo(52, 54, 32, 54)
    camino.quadTo(12, 54, 12, 34)
    p.drawPath(camino)
    _pluma(p, t)
    p.drawPolyline(_poli((8, 18), (8, 34), (12, 46), (22, 56), (42, 56), (52, 46), (56, 34), (56, 18)))
    p.drawLine(QPointF(4, 18), QPointF(60, 18))
    _pluma(p, a, 4)
    p.drawLine(QPointF(18, 56), QPointF(18, 62))


def cubo(p, t, a, m):
    _pluma(p, t)
    p.drawPolygon(_poli((32, 8), (54, 20), (54, 44), (32, 56), (10, 44), (10, 20)))
    p.drawPolyline(_poli((10, 20), (32, 32), (54, 20)))
    _pluma(p, a)
    p.drawLine(QPointF(32, 32), QPointF(32, 56))


def olla(p, t, a, m):
    _relleno(p, m)
    p.drawPolygon(_poli((16, 26), (48, 26), (45, 50), (19, 50)))
    _pluma(p, t)
    p.drawPolygon(_poli((10, 14), (54, 14), (48, 54), (16, 54)))
    _pluma(p, a, 4)
    p.drawLine(QPointF(32, 54), QPointF(32, 62))


def comparar(p, t, a, m):
    _pluma(p, t)
    p.drawLine(QPointF(8, 56), QPointF(56, 56))
    _relleno(p, a)
    p.drawRect(QRectF(14, 30, 10, 24))
    _relleno(p, m)
    p.drawRect(QRectF(30, 16, 10, 38))
    _pluma(p, t)
    p.drawLine(QPointF(50, 8), QPointF(50, 24))
    p.drawLine(QPointF(42, 16), QPointF(58, 16))


def vaciar(p, t, a, m):
    _pluma(p, t)
    p.drawLine(QPointF(10, 16), QPointF(54, 16))
    p.drawPolyline(_poli((24, 16), (24, 9), (40, 9), (40, 16)))
    p.drawPolyline(_poli((15, 16), (19, 56), (45, 56), (49, 16)))
    _pluma(p, a, 3)
    p.drawLine(QPointF(28, 26), QPointF(28, 46))
    p.drawLine(QPointF(36, 26), QPointF(36, 46))


def sensibilidad(p, t, a, m):
    _pluma(p, t)
    p.drawPolyline(_poli((8, 8), (8, 56), (58, 56)))
    _pluma(p, a)
    camino = QPainterPath(QPointF(12, 14))
    camino.cubicTo(QPointF(22, 44), QPointF(36, 50), QPointF(56, 50))
    p.drawPath(camino)
    _relleno(p, m)
    for x, y in ((14, 20), (24, 38), (40, 47)):
        p.drawEllipse(QPointF(x, y), 4, 4)


def mapas(p, t, a, m):
    _pluma(p, t, 3)
    for i in range(4):
        for j in range(4):
            if (i + j) % 3 == 0:
                _relleno(p, a)
            elif (i + j) % 3 == 1:
                _relleno(p, m)
            else:
                _pluma(p, t, 3)
            p.drawRect(QRectF(8 + 12.5 * i, 8 + 12.5 * j, 10, 10))


def tema_icono(p, t, a, m):
    _pluma(p, t)
    p.drawEllipse(QPointF(32, 32), 22, 22)
    _relleno(p, t)
    camino = QPainterPath(QPointF(32, 10))
    camino.arcTo(QRectF(10, 10, 44, 44), 90, 180)
    p.drawPath(camino)


def panel(p, t, a, m):
    _pluma(p, t)
    p.drawRoundedRect(QRectF(8, 12, 48, 40), 3, 3)
    _relleno(p, a)
    p.drawRect(QRectF(40, 14, 14, 36))


def cinta(p, t, a, m):
    _pluma(p, t)
    p.drawRoundedRect(QRectF(8, 12, 48, 40), 3, 3)
    _relleno(p, a)
    p.drawRect(QRectF(10, 14, 44, 10))


def ayuda(p, t, a, m):
    _pluma(p, t)
    p.drawEllipse(QPointF(32, 32), 24, 24)
    _pluma(p, a, 5)
    camino = QPainterPath(QPointF(24, 24))
    camino.cubicTo(QPointF(24, 12), QPointF(42, 12), QPointF(40, 26))
    camino.cubicTo(QPointF(38, 32), QPointF(32, 32), QPointF(32, 38))
    p.drawPath(camino)
    p.drawPoint(QPointF(32, 46))


def espacio(p, t, a, m):
    _pluma(p, t)
    p.drawRect(QRectF(8, 10, 48, 44))
    p.drawLine(QPointF(8, 20), QPointF(56, 20))
    _relleno(p, a)
    p.drawRect(QRectF(42, 22, 12, 30))
    _pluma(p, t, 3)
    p.drawRect(QRectF(10, 22, 6, 30))


def reloj_icono(p, t, a, m):
    """El icono de TapFlow (geometría de ``herramientas/iconos.py``) con los colores del tema."""
    P = tema.PALETA
    escala = 64 / 256
    p.save()
    p.scale(escala, escala)
    _relleno(p, P.get("RELOJ_FONDO", "#13203B"))
    p.drawRoundedRect(QRectF(8, 8, 240, 240), 52, 52)
    _relleno(p, P.get("RELOJ_TAPAS", "#5B8DEF"))
    p.drawRoundedRect(QRectF(58, 38, 140, 20), 7, 7)
    p.drawRoundedRect(QRectF(58, 198, 140, 20), 7, 7)
    _pluma(p, P.get("RELOJ_MARCO", "#DCE6FA"), 9)
    p.drawPolyline(_poli((76, 60), (76, 80), (120, 128), (76, 176), (76, 196)))
    p.drawPolyline(_poli((180, 60), (180, 80), (136, 128), (180, 176), (180, 196)))
    g = QLinearGradient(QPointF(80, 90), QPointF(80, 190))
    g.setColorAt(0, QColor("#FFD27A"))
    g.setColorAt(1, QColor(P.get("ACERO_LIQUIDO", "#F3A847")))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(g))
    p.drawPolygon(_poli((92, 92), (164, 92), (128, 124)))
    p.drawPolygon(_poli((86, 192), (170, 192), (170, 182), (128, 154), (86, 182)))
    p.drawRect(QRectF(125, 120, 6, 50))
    p.restore()


FIGURAS = {
    "abrir": abrir, "guardar": guardar, "excel": excel, "pdf": pdf, "csv": csv, "calcular": calcular, "restablecer": restablecer,
    "copiar": copiar, "horno": horno, "cubo": cubo, "olla": olla, "comparar": comparar, "vaciar": vaciar,
    "sensibilidad": sensibilidad, "mapas": mapas, "tema": tema_icono, "panel": panel, "cinta": cinta, "ayuda": ayuda,
    "espacio": espacio, "reloj": reloj_icono,
}


def icono(nombre: str) -> QIcon:
    """El icono ``nombre`` en los colores del tema activo."""
    P = tema.PALETA
    t, a, m = P["TEXTO_2"], P["ACENTO"], P["ACERO_LIQUIDO"]
    resultado = QIcon()
    for lado in (20, 32, 64):
        imagen = QPixmap(lado * 2, lado * 2)
        imagen.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(imagen)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        pintor.scale(lado * 2 / 64, lado * 2 / 64)
        FIGURAS[nombre](pintor, t, a, m)
        pintor.end()
        imagen.setDevicePixelRatio(2.0)
        resultado.addPixmap(imagen)
    return resultado
