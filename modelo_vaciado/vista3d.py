"""Vista 3D representativa del horno y del vaciado (Matplotlib, sin Qt).

La cavidad del programa guarda, para cada capa de 10 mm y cada columna de X, el área de la cavidad; dividida entre el paso es el
ancho de la cavidad en Z. La vista supone la cavidad simétrica respecto del plano del eje (Z = 0) y la dibuja **cortada por ese
plano**: la mitad trasera de la pared, el baño de esa mitad con su superficie libre y la cara del corte, como en un modelo
seccionado. Es una representación para ver el vaciado, no una medición: la forma exacta en planta la usa el cálculo, no el dibujo.

El horno se gira con el ángulo de basculado (positivo hacia la piquera: la nariz baja), de modo que el baño queda horizontal. Bajo
la salida de la piquera se dibujan el chorro, con un grosor que sigue al caudal, y una olla esquemática que se llena con el acero
vaciado.

Ejes del dibujo: x = X del horno (girada), y = Z del horno (profundidad), z = altura (Y del horno, girada). Todo en mm.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class MallaHorno:
    x: np.ndarray            # (nx,) X de las columnas, mm
    y: np.ndarray            # (ny,) cota de cada capa, mm
    mitad: np.ndarray        # (ny, nx) medio ancho de la cavidad en Z, mm (0: fuera de la cavidad)
    piquera_x: float
    piquera_y_boca: float
    piquera_y_salida: float
    diametro: float

    def mitad_en(self, y: float, columna: int) -> float:
        """Medio ancho en Z a la cota ``y`` en una columna (interpolado entre capas)."""
        return float(np.interp(y, self.y, self.mitad[:, columna], left=0.0, right=float(self.mitad[-1, columna])))

    @property
    def fondo(self) -> np.ndarray:
        """Cota del piso en cada columna (la primera capa con cavidad; nan si la columna está vacía)."""
        hay = self.mitad > 0
        primera = np.argmax(hay, axis=0)
        f = self.y[primera].astype(float)
        f[~hay.any(axis=0)] = np.nan
        return f


def malla_de(cav, piquera, diametro: float, n_x: int = 72, n_y: int = 34) -> MallaHorno:
    """La malla reducida de una ``Cavidad`` (columnas y capas tomadas a intervalos regulares, con el ancho máximo del tramo)."""
    ancho = cav.area / cav.paso                                  # ancho en Z, mm
    cols = np.linspace(0, len(cav.x) - 1, n_x + 1).astype(int)
    capas = np.linspace(0, len(cav.y_inferior) - 1, n_y).astype(int)
    x = np.array([cav.x[(a + b) // 2] for a, b in zip(cols[:-1], cols[1:])])
    reducido = np.array([[ancho[k, a:max(b, a + 1)].max() for a, b in zip(cols[:-1], cols[1:])] for k in capas])
    return MallaHorno(x, cav.y_inferior[capas] + cav.paso / 2, reducido / 2.0, float(piquera.x), float(piquera.y_boca),
                      float(piquera.y_salida), float(diametro))


def girar(x, y, angulo: float):
    """Gira el plano X–Y del horno con el basculado: un ángulo positivo baja el lado de la piquera (−X)."""
    t = math.radians(angulo)
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    return x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)


@dataclass(frozen=True)
class Estado:
    """Lo que la vista muestra en un instante de la colada."""

    t: float                 # s
    masa: float              # t en el horno
    angulo: float            # grados
    y_eje: float             # cota del baño en el eje, mm (marco del horno)
    caudal: float            # t/s
    caudal_maximo: float     # t/s (para el grosor del chorro)
    fraccion_olla: float     # 0–1, lo vaciado respecto del total de la colada


def estado_de(resultado, i: int) -> Estado:
    """El instante ``i`` de un resultado del horno con cavidad 3D (``simulacion.Resultado``)."""
    r = resultado
    tabla = r.contexto.tabla
    m, a = float(r.masa[i]), float(r.angulo[i])
    total = float(r.masa[0] - r.masa[-1]) or 1.0
    return Estado(float(r.t[i]), m, a, float(tabla.y_eje(m, a)), float(r.caudal[i]), float(np.max(r.caudal)) or 1.0,
                  float(r.masa[0] - m) / total)


def superficie_bano(malla: MallaHorno, y_eje: float, angulo: float, n_s: int = 9):
    """La superficie libre del baño en la mitad trasera (Z ≥ 0): arreglos X, Z, Y con nan fuera del baño, en el marco del horno."""
    t = math.tan(math.radians(angulo))
    y_b = y_eje - t * malla.x                                  # cota del plano del baño en cada columna
    fondo = malla.fondo
    s = np.linspace(0.0, 1.0, n_s)
    X = np.tile(malla.x, (n_s, 1))
    Y = np.tile(y_b, (n_s, 1))
    mitad = np.array([malla.mitad_en(y_b[j], j) if np.isfinite(fondo[j]) and y_b[j] > fondo[j] else np.nan
                      for j in range(len(malla.x))])
    Z = np.outer(s, mitad)
    Y[:, ~np.isfinite(mitad)] = np.nan
    return X, Z, Y


def cara_del_corte(malla: MallaHorno, y_eje: float, angulo: float):
    """El polígono del baño en el plano del corte (Z = 0), en el marco del horno: lista de (x, y), o vacía."""
    t = math.tan(math.radians(angulo))
    fondo = malla.fondo
    arriba, abajo = [], []
    for j, x in enumerate(malla.x):
        yb = y_eje - t * x
        if np.isfinite(fondo[j]) and yb > fondo[j]:
            arriba.append((x, min(yb, malla.y[-1])))
            abajo.append((x, fondo[j]))
    return arriba + abajo[::-1]


def dibujar(ax, malla: MallaHorno, e: Estado, colores: dict) -> None:
    """Dibuja el horno cortado, el baño, el chorro y la olla en unos ejes 3D de Matplotlib (los limpia antes)."""
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    ax.clear()
    ax.computed_zorder = False          # se dibuja en el orden del código: pared, piso, baño, corte, olla y chorro
    a = e.angulo
    # pared trasera (Z = +mitad): superficie translúcida con su malla, piso de la mitad trasera y contorno del corte
    X, Y = np.meshgrid(malla.x, malla.y)
    Z = np.where(malla.mitad > 0, malla.mitad, np.nan)
    gx, gy = girar(X, Y, a)
    ax.plot_surface(gx, Z, gy, color=colores["pared"], alpha=0.16, linewidth=0, shade=False)
    ax.plot_wireframe(gx, Z, gy, rstride=4, cstride=6, color=colores["pared"], linewidth=0.45, alpha=0.6)
    fondo = malla.fondo
    ok = np.isfinite(fondo)
    fx, fy = malla.x[ok], fondo[ok]
    s_ = np.linspace(0, 1, 6)
    FZ = np.outer(s_, [malla.mitad_en(y + 1.0, j) for j, y in zip(np.nonzero(ok)[0], fy)])
    gfx, gfy = girar(np.tile(fx, (len(s_), 1)), np.tile(fy, (len(s_), 1)), a)
    ax.plot_surface(gfx, FZ, gfy, color=colores["piso"], alpha=0.55, linewidth=0, shade=True)
    perfil_x = np.concatenate([[fx[0]], fx, [fx[-1]]])
    perfil_y = np.concatenate([[malla.y[-1]], fy, [malla.y[-1]]])
    cx, cy = girar(perfil_x, perfil_y, a)
    ax.plot(cx, np.zeros_like(cx), cy, color=colores["corte"], linewidth=1.8)
    # baño: superficie libre y cara del corte
    BX, BZ, BY = superficie_bano(malla, e.y_eje, a)
    if np.isfinite(BY).any():
        bx, by = girar(BX, BY, a)
        ax.plot_surface(bx, BZ, by, color=colores["acero"], linewidth=0, antialiased=True, shade=True, alpha=0.95)
    cara = cara_del_corte(malla, e.y_eje, a)
    if len(cara) >= 3:
        px, py = girar([p[0] for p in cara], [p[1] for p in cara], a)
        ax.add_collection3d(Poly3DCollection([list(zip(px, np.zeros(len(px)), py))], facecolor=colores["acero_corte"],
                                             edgecolor=colores["acero"], linewidth=0.6))
    # piquera, chorro y olla
    sx, sy = girar([malla.piquera_x, malla.piquera_x], [malla.piquera_y_boca, malla.piquera_y_salida], a)
    ax.plot(sx, [0, 0], sy, color=colores["corte"], linewidth=2.2)
    alto_olla, radio_olla = 2600.0, 1500.0
    tope_olla = float(sy[1]) - 900.0             # la olla, bajo la salida de la piquera
    piso_olla = tope_olla - alto_olla
    xo = float(sx[1])
    ang = np.linspace(0, 2 * math.pi, 40)
    for z in (piso_olla, tope_olla):
        ax.plot(xo + radio_olla * np.cos(ang), radio_olla * np.sin(ang), np.full_like(ang, z), color=colores["pared"], linewidth=0.8)
    for k in range(0, 40, 10):
        ax.plot([xo + radio_olla * math.cos(ang[k])] * 2, [radio_olla * math.sin(ang[k])] * 2, [piso_olla, tope_olla],
                color=colores["pared"], linewidth=0.6)
    nivel = piso_olla + alto_olla * min(max(e.fraccion_olla, 0.0), 1.0)
    if e.fraccion_olla > 0.002:
        r_, th = np.meshgrid(np.linspace(0, radio_olla * 0.98, 5), ang)
        ax.plot_surface(xo + r_ * np.cos(th), r_ * np.sin(th), np.full_like(r_, nivel), color=colores["acero"], linewidth=0,
                        shade=False, alpha=0.95)
    if e.caudal > 0:
        grosor = 1.5 + 7.0 * e.caudal / e.caudal_maximo
        ax.plot([xo, xo], [0, 0], [float(sy[1]), piso_olla + max(alto_olla * e.fraccion_olla, 40.0)], color=colores["acero"],
                linewidth=grosor, solid_capstyle="round")
    # encuadre
    todo_x = np.concatenate([gx[np.isfinite(Z)], [xo - radio_olla, xo + radio_olla]])
    todo_z = np.concatenate([gy[np.isfinite(Z)], [piso_olla]])
    ax.set_xlim(todo_x.min() - 300, todo_x.max() + 300)
    ax.set_ylim(-float(np.nanmax(Z)) - 300, float(np.nanmax(Z)) + 300)
    ax.set_zlim(todo_z.min() - 200, todo_z.max() + 300)
    ax.set_box_aspect((np.ptp(ax.get_xlim()), np.ptp(ax.get_ylim()), np.ptp(ax.get_zlim())), zoom=1.45)
    ax.set_axis_off()
