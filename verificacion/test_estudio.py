"""Interfaz «Estudio» (propuesta): temas, reparto de las páginas en paneles, cinta, búsqueda de comandos, rótulos que se
arrastran y cambio de tema sin perder los datos."""

import math
from pathlib import Path

import pytest

pytest.importorskip("PySide6")

from modelo_vaciado import escenarios as es  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture
def qapp():
    from modelo_vaciado.ventana import aplicacion_qt, preparar

    q = aplicacion_qt()
    yield q
    preparar(q)                     # deja la paleta de la ventana de siempre para las demás pruebas


@pytest.mark.parametrize("nombre_tema", ["oscuro", "claro"])
def test_abre_calcula_y_reparte_las_paginas(qapp, nombre_tema):
    from modelo_vaciado.estudio.ventana import VentanaEstudio, preparar
    from modelo_vaciado.interfaz import tema

    preparar(qapp, nombre_tema)
    assert tema.DISENO == f"estudio-{nombre_tema}"
    v = VentanaEstudio(nombre_tema=nombre_tema)
    assert v.icono_cargado and "horno3d" not in v.paginas          # la vista 3D se arma al primer uso
    h = v.paginas["horno"]
    assert h.compacta and h.resultado.tiempo == pytest.approx(es.correr(es.nuevo("horno_olla")).tiempo)
    assert v.lienzo.currentWidget() is h.pestanas and v.pila_datos.currentWidget() is h.columna_datos
    assert h.pestanas.tabPosition() == h.pestanas.TabPosition.South
    assert h.botones_archivo.isHidden() and h.titular.isHidden()
    assert v.lecturas[0][1].text() == h.tiempo_texto()
    v.elegir("olla")
    assert v.lecturas[0][1].text() == v.paginas["olla"].tiempo_texto()
    assert not v.acciones["mapas"].isEnabled() and v.acciones["sensibilidad"].isEnabled()
    v.elegir("horno3d")
    assert v.paginas["horno3d"].resultado is not None and v.acciones["mapas"].isEnabled()
    assert v.lectura_vista.text().endswith("cavidad 3D")
    v.close()


def test_rotulo_que_se_arrastra_y_marca_de_estado(qapp):
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QMouseEvent

    from modelo_vaciado.estudio.ventana import VentanaEstudio, preparar

    preparar(qapp, "oscuro")
    v = VentanaEstudio()
    p = v.paginas["horno"]
    rotulo = p.filas["diametro_mm"][0]
    assert rotulo.texto == "Diámetro" and "◆" not in rotulo.text() and "●" in rotulo.text()   # cota del plano
    antes = p.campos["diametro_mm"].value()

    def evento(tipo, x):
        return QMouseEvent(tipo, QPointF(x, 5), QPointF(x, 5), Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                           Qt.KeyboardModifier.NoModifier)

    rotulo.mousePressEvent(evento(QMouseEvent.Type.MouseButtonPress, 10))
    rotulo.mouseMoveEvent(evento(QMouseEvent.Type.MouseMove, 30))          # 20 px: cinco pasos de 5 mm
    rotulo.mouseReleaseEvent(evento(QMouseEvent.Type.MouseButtonRelease, 30))
    assert p.campos["diametro_mm"].value() == pytest.approx(antes + 25.0)
    assert "◐" in rotulo.text()                                             # modificado: dato del usuario
    assert p.campos["area_cm2"].value() == pytest.approx(math.pi * (antes + 25) ** 2 / 400, rel=1e-3)
    v.close()


def test_cinta_busqueda_paneles_y_cambio_de_tema(qapp, tmp_path):
    from PySide6.QtCore import QSettings

    from modelo_vaciado.estudio.ventana import VentanaEstudio, cambiar_tema, preparar

    preparar(qapp, "oscuro")
    v = VentanaEstudio(RAIZ / "ejemplos" / "olla_distribuidor" / "02_valvula_80.json")
    assert v._clave == "olla" and v.paginas["olla"].campos["diametro_mm"].value() == 80.0
    assert not v.ejecutar_comando("no existe")
    assert v.ejecutar_comando("vaciar")                                     # sin distinguir mayúsculas
    assert v.ejecutar_comando("Añadir") and v.actual().pestanas.tabText(v.actual().pestanas.currentIndex()) == "Comparar"
    assert len(v.paginas["olla"].comparados) == 1
    v.cinta.plegar(True)
    assert v.cinta.cuerpo.isHidden()
    v.panel_resultado.hide()
    v.restablecer_espacio()
    assert not v.cinta.cuerpo.isHidden() and not v.panel_resultado.isHidden()
    assert "Tiempo de vaciado" in v.resumen_texto()
    ajustes = QSettings(str(tmp_path / "a.ini"), QSettings.Format.IniFormat)
    v.recordar(ajustes)
    assert ajustes.value("vista") == "olla" and ajustes.value("tema") == "oscuro"
    v.paginas["horno"].campos["cd"].setValue(0.65)
    w = cambiar_tema(v, "claro")
    assert w.nombre_tema == "claro" and w._clave == "olla"
    assert w.paginas["horno"].campos["cd"].value() == pytest.approx(0.65)
    assert w.paginas["olla"].campos["diametro_mm"].value() == 80.0
    w.close()


def test_iconos_y_paleta_base(qapp):
    from modelo_vaciado.estudio import iconos
    from modelo_vaciado.estudio.ventana import preparar
    from modelo_vaciado.interfaz import tema
    from modelo_vaciado.ventana import Lienzo, preparar as preparar_clasica
    from modelo_vaciado.ventana_tiempo import PaginaTiempo

    preparar(qapp, "claro")
    for nombre in iconos.FIGURAS:
        assert not iconos.icono(nombre).isNull()
    preparar_clasica(qapp)                  # restablece la paleta de la ventana de siempre
    assert tema.DISENO == "vaciat" and tema.PALETA["FONDO"] == tema.PALETA_TAPFLOW["FONDO"] and "SERIE_1" not in tema.PALETA
    p = PaginaTiempo("horno_olla", Lienzo)          # la página suelta conserva sus botones y su modo normal
    assert p.compacta is False and not p.botones_archivo.isHidden()
    p.close()
