"""Ventana «Estudio»: temas, reparto de las páginas, un solo botón por comando, línea de tiempo común, avisos, rótulos que se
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
    assert h.pestanas.tabBar().isHidden()                          # las pestañas se eligen con la barra y el selector
    assert h.botones_archivo.isHidden() and h.titular.isHidden()
    assert v.lecturas[0][1].text() == h.tiempo_texto()
    v.elegir("olla")
    assert v.lecturas[0][1].text() == v.paginas["olla"].tiempo_texto()
    v.ver_hoja("analisis")
    assert v.selector.textos() == ["Sensibilidad"] and len(v.paginas["olla"].sensibilidad[0]) == 11       # se calcula al abrirla
    v.elegir("horno3d")
    assert v.paginas["horno3d"].resultado is not None and v.selector.textos() == ["Límites", "Mapas"]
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


def test_un_boton_por_comando_y_todo_en_el_menu(qapp):
    from PySide6.QtWidgets import QToolButton

    from modelo_vaciado.estudio.ventana import HOJAS, VentanaEstudio, preparar

    preparar(qapp, "oscuro")
    v = VentanaEstudio()

    def del_menu(menu):
        for a in menu.actions():
            yield from del_menu(a.menu()) if a.menu() else [a]

    en_menu = [a for m in v.menuBar().actions() for a in del_menu(m.menu())]
    for clave, a in v.acciones.items():
        if clave not in ("horno", "exportar"):                 # «Horno» lleva a una de las dos vistas del menú; «Exportar» lo abre
            assert en_menu.count(a) == 1, clave
    botones = [b.defaultAction() for b in v.findChildren(QToolButton) if b.defaultAction() in v.acciones.values()]
    assert len(botones) == len(set(botones)) == 8
    atajos = [a.shortcut().toString() for a in v.acciones.values() if not a.shortcut().isEmpty()]
    assert len(atajos) == len(set(atajos))
    v.elegir("horno3d")
    for clave, hojas in HOJAS.items():                         # ninguna pestaña de las páginas queda sin acceso
        p = v.paginas[clave].pestanas
        assert {d[1] for dibujos in hojas.values() for d in dibujos} == {p.tabText(i) for i in range(p.count())}
    v.close()


def test_linea_de_tiempo_comun_y_avisos(qapp, tmp_path):
    from modelo_vaciado.estudio.ventana import VentanaEstudio, preparar

    preparar(qapp, "oscuro")
    v = VentanaEstudio()
    v.show()
    p = v.paginas["horno"]
    n = len(p.resultado.t)
    v.linea.deslizador.setValue(500)                           # el deslizador lleva el esquema y las tendencias a ese instante
    assert p.reproductor.t == pytest.approx(p.resultado.tiempo / 2, rel=0.01)
    assert p._i == p.reproductor.i == v.tendencias.lista[0].i and 0 < p._i < n - 1
    assert v.linea.reloj.text() == "5:11 / 10:22 min"
    assert [x.titulo for x in v.tendencias.lista] == ["Acero en el horno", "Caudal", "Acero sobre el orificio"]
    v._reproducir()
    assert p.reproductor.reproduciendo
    v.elegir("olla")
    assert not p.reproductor.reproduciendo and v.linea.reproductor is v.paginas["olla"].reproductor
    assert v.tendencias.lista[-1].titulo == "Carga motriz"     # en la olla la carga no es la altura: tiene su curva
    assert v.guardar_imagen(tmp_path / "olla.png") and (tmp_path / "olla.png").stat().st_size > 5000
    v.elegir("horno")
    assert v.franja.isHidden()
    p.campos["acero_final_t"].setValue(600.0)                  # entrada no válida: la franja dice el motivo y la cifra se borra
    assert not p.calcular()
    assert not v.franja.isHidden() and "menor que el acero al inicio" in v.franja.text() and v.lecturas[0][1].text() == "—"
    p.campos["acero_final_t"].setValue(150.0)
    assert p.calcular() and v.franja.isHidden()
    assert v.abrir_ruta(RAIZ / "ejemplos" / "horno_cavidad_3d" / "01_magnesita_escalones.json")       # cada archivo abre su vista
    assert v._clave == "horno3d" and v.paginas["horno3d"].resultado.tiempo == pytest.approx(413.4, abs=1.0)
    v.close()


def test_secciones_que_se_pliegan_con_su_resumen(qapp):
    from modelo_vaciado.estudio.ventana import VentanaEstudio, preparar

    preparar(qapp, "oscuro")
    v = VentanaEstudio()
    v.elegir("olla")
    s = {x.titulo: x for x in v.secciones["olla"]}
    assert s["Recipiente"].abierta and not s["Hidráulica"].abierta and not s["Distribuidor"].abierta
    assert s["Hidráulica"].valor.text().startswith("C_d 0")
    v.paginas["olla"].campos["cd"].setValue(0.6)
    assert s["Hidráulica"].valor.text().startswith("C_d 0") and "600" in s["Hidráulica"].valor.text()   # sigue al dato
    s["Hidráulica"].abrir(True)
    assert s["Hidráulica"].valor.text() == ""
    v.elegir("horno3d")
    h = v.paginas["horno3d"]                                   # sólo se ven los datos del modelo elegido
    assert not h.cd.isHidden() and h.k_entrada.isHidden() and h.pasos.isHidden() and h.angulo_fijo.isHidden()
    h.tipo.setCurrentIndex(h.tipo.findData("escalones"))
    assert not h.pasos.isHidden()
    v.close()


def test_paneles_sesion_y_cambio_de_tema(qapp, tmp_path):
    from PySide6.QtCore import QSettings

    from modelo_vaciado.estudio.ventana import VentanaEstudio, cambiar_tema, preparar

    preparar(qapp, "oscuro")
    v = VentanaEstudio(RAIZ / "ejemplos" / "olla_distribuidor" / "02_valvula_80.json")
    assert v._clave == "olla" and v.paginas["olla"].campos["diametro_mm"].value() == 80.0
    assert v.paginas["olla"].caja_comparar.isHidden() and not v.paginas["olla"].sin_comparar.isHidden()
    v.acciones["comparar"].trigger()
    assert v._hoja == "comparar" and len(v.paginas["olla"].comparados) == 1 and not v.paginas["olla"].caja_comparar.isHidden()
    assert v.panel_resultado.isHidden()                        # «Resultado» sólo acompaña al vaciado
    v.ver_hoja("vaciado")
    assert not v.panel_resultado.isHidden()
    v.acciones["panel_resultado"].trigger()
    assert v.panel_resultado.isHidden() and not v.acciones["panel_resultado"].isChecked()
    ajustes = QSettings(str(tmp_path / "a.ini"), QSettings.Format.IniFormat)
    v.recordar(ajustes)
    assert ajustes.value("vista") == "olla" and ajustes.value("tema") == "oscuro"
    v.restablecer_espacio()
    assert not v.panel_resultado.isHidden()
    v.restaurar(ajustes)
    assert v.panel_resultado.isHidden()
    assert "Tiempo de vaciado" in v.resumen_texto()
    v.paginas["horno"].campos["cd"].setValue(0.65)
    v.elegir("horno3d")
    v.paginas["horno3d"].diametro.setValue(230.0)
    v.elegir("olla")
    w = cambiar_tema(v, "claro")
    assert w.nombre_tema == "claro" and w._clave == "olla" and w.panel_resultado.isHidden()
    assert w.paginas["horno"].campos["cd"].value() == pytest.approx(0.65)
    assert w.paginas["olla"].campos["diametro_mm"].value() == 80.0 and len(w.paginas["olla"].comparados) == 1
    assert w.paginas["horno3d"].diametro.value() == 230.0      # antes se perdía al cambiar de tema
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
