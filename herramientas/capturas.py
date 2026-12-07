"""Capturas de la ventana sin pantalla: ``python -m herramientas.capturas``.

Escribe en ``docs/figuras/ventana/`` una captura de cada escenario a 1 440 × 880 (el tamaño con que abre la ventana) y a
1 280 × 720 (la pantalla más pequeña que se considera), y una de la vista del horno con la cavidad 3D. Con ``--estudio`` escribe
en ``docs/figuras/estudio/`` las de la interfaz «Estudio», en sus dos temas.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_SCALE_FACTOR", "1")

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
CARPETA = RAIZ / "docs" / "figuras" / "ventana"


def estudio() -> int:
    import warnings

    from modelo_vaciado.estudio.ventana import VentanaEstudio, preparar
    from modelo_vaciado.ventana import aplicacion_qt

    warnings.filterwarnings("ignore")
    qapp = aplicacion_qt()
    carpeta = RAIZ / "docs" / "figuras" / "estudio"
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre_tema in ("oscuro", "claro"):
        hoja = preparar(qapp, nombre_tema)
        v = VentanaEstudio(nombre_tema=nombre_tema)
        v.setStyleSheet(hoja)
        v.show()

        def foto(nombre: str):
            for _ in range(6):
                qapp.processEvents()
            ruta = carpeta / f"{nombre_tema}_{nombre}.png"
            v.grab().save(str(ruta))
            print(ruta.relative_to(RAIZ))

        v.resize(1440, 880)
        v.elegir("horno")
        foto("horno")
        v.actual().pestanas.setCurrentIndex(1)
        foto("horno_esquema")
        v.actual().pestanas.setCurrentIndex(0)
        v.elegir("olla")
        foto("olla")
        v.elegir("horno3d")
        foto("horno3d")
        v.elegir("horno")
        v.cinta.plegar(True)
        v.panel_resultado.hide()
        foto("horno_cinta_plegada")
        v.cinta.plegar(False)
        v.panel_resultado.show()
        v.cinta.elegir(1)
        v.resize(1280, 720)
        foto("analisis_1280x720")
        v.close()
    return 0


def main() -> int:
    if "--estudio" in sys.argv[1:]:
        return estudio()
    import warnings

    from modelo_vaciado.ventana import Ventana, aplicacion_qt, preparar

    warnings.filterwarnings("ignore")
    qapp = aplicacion_qt()
    CARPETA.mkdir(parents=True, exist_ok=True)
    hoja = preparar(qapp)
    v = Ventana()
    v.setStyleSheet(hoja)
    v.show()

    def foto(nombre: str):
        for _ in range(5):
            qapp.processEvents()
        ruta = CARPETA / f"{nombre}.png"
        v.grab().save(str(ruta))
        print(ruta.relative_to(RAIZ))

    for ancho, alto in ((1440, 880), (1280, 720)):
        v.resize(ancho, alto)
        for i, sufijo in enumerate(("horno", "olla")):
            v._elegir(i)
            foto(f"{sufijo}_{ancho}x{alto}")
    v.resize(1440, 880)
    v._elegir(0)
    v.horno.elegir(1)
    foto("horno_cavidad_3d_1440x880")
    v.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
