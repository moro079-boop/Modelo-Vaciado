"""Capturas de la ventana sin pantalla, en sus dos temas: ``python -m herramientas.capturas``.

Escribe en ``docs/figuras/estudio/`` las vistas del horno (cálculo directo, esquema, vista 3D a media colada y series de la
cavidad 3D) y de la olla a 1 440 × 880, la
cinta plegada y la pestaña «Análisis» a 1 280 × 720 (la pantalla más pequeña que se considera).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_SCALE_FACTOR", "1")

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))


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
        foto("olla_3d")
        v.actual().pestanas.setCurrentIndex(1)
        foto("olla")
        v.actual().pestanas.setCurrentIndex(0)
        v.elegir("horno3d")
        vista = v.actual().vista3d
        vista.ir_a(vista._duracion() * 0.45)              # la animación a media colada
        foto("horno3d")
        v.actual().pestanas.setCurrentIndex(1)
        foto("horno3d_colada")
        v.actual().pestanas.setCurrentIndex(0)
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
    return estudio()


if __name__ == "__main__":
    raise SystemExit(main())
