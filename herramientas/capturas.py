"""Capturas de la ventana sin pantalla, en sus dos temas: ``python -m herramientas.capturas``.

Escribe en ``docs/figuras/estudio/`` las tres vistas a media colada, las gráficas, el análisis y la comparación a 1 440 × 880, y
el horno con cavidad 3D a 1 280 × 720 (la pantalla más pequeña que se considera).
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
        for vista in ("horno", "horno3d", "olla"):
            v.elegir(vista)
            r = v.actual().reproductor
            r.ir_a(r.duracion * 0.45)                     # el vaciado a media colada
            foto(vista)
        v.elegir("horno3d")
        v.ver_dibujo(1)
        foto("horno3d_corte")
        v.ver_dibujo(2)
        foto("horno3d_graficas")
        v.ver_dibujo(0)
        v.elegir("horno")
        v.ver_hoja("analisis")
        foto("horno_analisis")
        p = v.actual()
        v._anadir_a_comparacion()
        p.campos["diametro_mm"].setValue(240.0)
        p.nombre.setText("Piquera de 240 mm")
        p.calcular()
        v._anadir_a_comparacion()
        foto("horno_comparar")
        v.ver_hoja("vaciado")
        v.elegir("horno3d")
        v.resize(1280, 720)
        foto("horno3d_1280x720")
        v.close()
    return 0


def main() -> int:
    return estudio()


if __name__ == "__main__":
    raise SystemExit(main())
