"""Vista 3D del horno y animación del vaciado (``vista3d``, ``ventana_3d``)."""

import math

import numpy as np
import pytest

from modelo_vaciado import escenario as ve
from modelo_vaciado import vista3d as v3
from modelo_vaciado.horno3d import niveles
from modelo_vaciado.horno3d.desgaste import Desgaste


@pytest.fixture(scope="module")
def caso():
    from pathlib import Path

    e = ve.abrir(Path(__file__).resolve().parent.parent / "ejemplos" / "horno_cavidad_3d" / "03_seguir_carga_segura.json")
    r = ve.correr(e, dt=1.0)
    cav = niveles.cavidad_de(ve.planta_de("pesqueria"), Desgaste(0.0, 0.0))
    return r, cav, v3.malla_de(cav, r.contexto.piquera, r.contexto.diametro)


def test_la_malla_conserva_el_ancho_de_la_cavidad(caso):
    r, cav, m = caso
    assert m.mitad.shape == (len(m.y), len(m.x)) and m.mitad.max() * 2 == pytest.approx((cav.area / cav.paso).max())
    assert np.all(np.diff(m.y) > 0) and np.nanmin(m.fondo) == pytest.approx(m.y[np.argmax((m.mitad > 0).any(axis=1))])


def test_el_bano_sigue_a_la_masa_y_al_angulo(caso):
    r, cav, m = caso
    inicio, fin = v3.estado_de(r, 0), v3.estado_de(r, len(r.t) - 1)
    assert inicio.masa > fin.masa and inicio.fraccion_olla == 0.0 and fin.fraccion_olla == pytest.approx(1.0)
    assert fin.angulo > inicio.angulo                       # el horno bascula hacia la piquera durante la colada
    _, Z0, Y0 = v3.superficie_bano(m, inicio.y_eje, inicio.angulo)
    _, Z1, Y1 = v3.superficie_bano(m, fin.y_eje, fin.angulo)
    assert np.isfinite(Y0).sum() > np.isfinite(Y1).sum() > 0   # con menos acero, el baño cubre menos piso
    vacio = v3.superficie_bano(m, float(np.nanmin(m.fondo)) - 100.0, 0.0)[2]
    assert not np.isfinite(vacio).any() and v3.cara_del_corte(m, float(np.nanmin(m.fondo)) - 100.0, 0.0) == []


def test_girar_baja_la_nariz_con_angulo_positivo():
    x, y = v3.girar([-1000.0, 1000.0], [0.0, 0.0], 10.0)
    assert y[0] < 0 < y[1] and x[1] == pytest.approx(1000 * math.cos(math.radians(10)))


def test_dibujo_y_animacion(caso, tmp_path):
    pytest.importorskip("PySide6")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from modelo_vaciado.estudio.ventana import VentanaEstudio, preparar
    from modelo_vaciado.ventana import aplicacion_qt
    from modelo_vaciado.ventana_3d import Vista3D, colores

    r, cav, m = caso
    fig = plt.figure()
    ax = fig.add_subplot(projection="3d")
    v3.dibujar(ax, m, v3.estado_de(r, len(r.t) // 2), {"pared": "#999", "corte": "#000", "acero": "#F3A847",
                                                      "acero_corte": "#D9822B", "piso": "#B39560"})
    fig.savefig(tmp_path / "v.png")
    plt.close(fig)
    assert (tmp_path / "v.png").stat().st_size > 5000

    qapp = aplicacion_qt()
    preparar(qapp, "oscuro")
    vista = Vista3D()
    assert set(colores()) == {"pared", "corte", "acero", "acero_corte", "piso"}
    vista.poner(r, m)
    vista.alternar()
    assert vista.reproduciendo
    antes = vista._t
    vista._avanzar()
    assert vista._t == pytest.approx(antes + 0.08 * 30)            # paso de 80 ms a × 30
    vista.ir_a(1e9)
    assert vista._t == pytest.approx(r.tiempo) and vista._i == len(r.t) - 1
    vista._avanzar()
    assert not vista.reproduciendo                                   # al terminar la colada se detiene
    vista.close()

    v = VentanaEstudio()
    v.elegir("horno3d")
    p = v.actual()
    assert p.pestanas.tabText(0) == "Vista 3D" and p.vista3d.resultado is p.resultado
    assert v.acciones["reproducir"].isEnabled()
    v._reproducir()
    assert p.vista3d.reproduciendo
    p.diametro.setValue(240.0)                                       # cambia un dato: se programa el recálculo
    assert p.esta_obsoleto and p._reloj.isActive()
    p._reloj.timeout.emit()
    assert not p.esta_obsoleto and p.vista3d.resultado is p.resultado and p.resultado.tiempo < 300
    assert p.vista3d._t == 0.0 and p.vista3d.reproduciendo           # el resultado nuevo empieza desde el inicio, sin pausar
    v.elegir("horno")                                                # al salir de una vista, su animación se detiene
    assert not p.vista3d.reproduciendo and p.pestanas is not v.lienzo.currentWidget()
    assert v.acciones["reproducir"].isEnabled()                      # el esquema del horno simplificado también se anima (MV-014)
    v.ver_dibujo(1)
    assert not v.acciones["reproducir"].isEnabled()                  # en «Gráficas» no hay nada que animar
    v.close()


def test_escena_de_la_olla_y_el_distribuidor():
    from pathlib import Path

    from modelo_vaciado import escenarios as es
    from modelo_vaciado.olla import GeometriaOlla
    from modelo_vaciado import colada_continua as cc
    from modelo_vaciado.vista3d_olla import EscenaOlla

    ejemplos = Path(__file__).resolve().parent.parent / "ejemplos" / "olla_distribuidor"
    e = es.abrir(ejemplos / "01_olla_pesqueria.json")
    r = es.correr(e)
    esc = EscenaOlla(r, e)
    # el perfil de revolución sale de la tabla de la olla: su radio es el de la cara caliente (regla del LWD), a 1 % (paso de capa)
    g = GeometriaOlla.de_datos(cc.cargar_planta("pesqueria")["olla"])
    z = 1500.0
    tabla_piso = float(g.espesor_piso)
    assert esc.perfil.radio(z) == pytest.approx(float(g.radio_cara_caliente(np.array([tabla_piso + z]))[0]), rel=0.01)
    assert esc.z_orificio == pytest.approx(e["destino"]["altura_salida_mm"] + e["hidraulica"]["caida_mm"])
    assert esc.nivel_distribuidor(0) == e["destino"]["nivel_mm"]                 # a nivel constante
    assert esc.velocidad == 300 and "t en la olla" in esc.texto(0)

    e2 = es.abrir(ejemplos / "04_llenado_distribuidor.json")
    r2 = es.correr(e2)
    esc2 = EscenaOlla(r2, e2)
    assert esc2.nivel_distribuidor(0) < esc2.nivel_distribuidor(len(r2.t) - 1)  # el distribuidor se llena
    e3 = es.abrir(ejemplos / "06_chorro_libre.json")
    esc3 = EscenaOlla(es.correr(e3), e3)
    assert esc3.nivel_distribuidor(5) < esc3.distribuidor.salida_tubo           # chorro libre: baño bajo la salida del tubo

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure()
    ax = fig.add_subplot(projection="3d")
    for escena in (esc, esc2, esc3):
        escena.dibujar(ax, len(escena.t) // 2, {"pared": "#999", "corte": "#000", "acero": "#F3A847", "acero_corte": "#D9822B",
                                                "piso": "#B39560"})
    plt.close(fig)


def test_vista_3d_en_la_ventana_de_la_olla():
    pytest.importorskip("PySide6")
    from modelo_vaciado.estudio.ventana import VentanaEstudio, preparar
    from modelo_vaciado.ventana import aplicacion_qt

    preparar(aplicacion_qt(), "oscuro")
    v = VentanaEstudio()
    v.elegir("olla")
    p = v.actual()
    assert p.pestanas.tabText(0) == "Vista 3D" and p.vista3d.resultado is p.resultado
    assert p.vista3d.velocidad.currentData() == 300 and v.acciones["reproducir"].isEnabled()
    v._reproducir()
    assert p.vista3d.reproduciendo
    p.campos["diametro_mm"].setValue(80.0)
    p._reloj.timeout.emit()                                    # el recálculo en vivo lleva el resultado nuevo a la vista 3D
    assert p.vista3d.resultado is p.resultado and p.vista3d._t == 0.0
    assert p.resultado.tiempo / 60 == pytest.approx(36.7, abs=0.2)
    assert v.paginas["horno"].vista3d is None
    v.close()
