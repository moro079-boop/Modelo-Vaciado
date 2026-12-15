"""Vista 3D representativa de la olla que se vacía en el distribuidor (Matplotlib, sin Qt).

La olla es un sólido de revolución: a cada altura sobre el orificio, el radio del círculo con el área de la superficie libre del
recipiente del cálculo (la olla de la planta con la regla del LWD o el recipiente que define el usuario). Bajo el orificio están la
válvula y el tubo largo, de largo igual a la caída del cálculo; su salida queda a la altura de la salida del tubo sobre el fondo
del distribuidor. El distribuidor es un prisma con el fondo de largo × ancho y las paredes en talud, con sus medidas del escenario.

Los dos recipientes se dibujan **cortados** por el plano vertical que pasa por el tubo (la mitad trasera, con la cara del corte),
como la vista del horno. El nivel de la olla y el del distribuidor siguen al resultado del cálculo; con el distribuidor a nivel
constante, su nivel es el de operación; con el chorro libre, se dibuja por debajo de la salida del tubo. Es una representación
para ver el vaciado, no una medición.

Ejes del dibujo: x a lo largo del distribuidor, y hacia el fondo de la vista, z altura sobre el fondo del distribuidor. Todo en mm.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PerfilOlla:
    alturas: np.ndarray      # mm sobre el orificio
    radios: np.ndarray       # mm

    def radio(self, h: float) -> float:
        return float(np.interp(h, self.alturas, self.radios))

    @property
    def alto(self) -> float:
        return float(self.alturas[-1])


def perfil_de(recipiente, masa_maxima: float, n: int = 60) -> PerfilOlla:
    """El perfil de revolución equivalente de un recipiente del cálculo directo (``flujo``): radio = √(área / π).

    En la olla tabulada el área sale de la propia tabla (masa entre alturas sucesivas), sin pasar del tope; en los recipientes
    de fórmula, de su área de la superficie libre."""
    if hasattr(recipiente, "masas") and hasattr(recipiente, "alturas"):
        m, h = np.asarray(recipiente.masas, dtype=float), np.asarray(recipiente.alturas, dtype=float)
        dh, dm = np.diff(h), np.diff(m)
        ok = dh > 0
        area = dm[ok] / recipiente.densidad / (dh[ok] / 1000.0)                # m²
        alturas = 0.5 * (h[:-1] + h[1:])[ok]
        radios = np.sqrt(area / math.pi) * 1000.0
        paso = max(1, len(alturas) // n)
        alturas, radios = alturas[::paso], radios[::paso]
        return PerfilOlla(np.concatenate([[0.0], alturas, [h[-1]]]), np.concatenate([[radios[0]], radios, [radios[-1]]]))
    masas = np.linspace(masa_maxima * 0.004, masa_maxima, n)
    alturas = np.array([recipiente.altura(m) for m in masas])
    radios = np.array([math.sqrt(recipiente.area_superficie(m) / math.pi) * 1000.0 for m in masas])
    orden = np.argsort(alturas)
    alturas, radios = alturas[orden], radios[orden]
    return PerfilOlla(np.concatenate([[0.0], alturas]), np.concatenate([[radios[0]], radios]))


@dataclass(frozen=True)
class Distribuidor:
    largo: float             # mm, fondo
    ancho: float             # mm, fondo
    talud: float             # grados
    alto: float              # mm, alto dibujado
    salida_tubo: float       # mm, salida del tubo sobre el fondo
    x_tubo: float            # mm, posición del tubo a lo largo del distribuidor

    def medio_largo(self, z: float) -> float:
        return self.largo / 2 + z * math.tan(math.radians(self.talud))

    def medio_ancho(self, z: float) -> float:
        return self.ancho / 2 + z * math.tan(math.radians(self.talud))


class EscenaOlla:
    """La escena de un resultado de ``escenarios.correr`` del escenario olla → distribuidor, cuadro a cuadro."""

    velocidad = 300                       # × tiempo real, por omisión: una olla tarda decenas de minutos

    def __init__(self, resultado, escenario: dict):
        r, c = resultado, resultado.config
        d = escenario.get("destino", {})
        self.resultado = r
        self.t = r.t
        maximo = getattr(c.recipiente, "capacidad", None) or c.acero_inicial * 1.15
        self.perfil = perfil_de(c.recipiente, max(maximo - c.talon, 1.0))
        salida = float(d.get("altura_salida_mm", 300.0))
        largo, ancho = float(d.get("largo_mm", 7000.0)), float(d.get("ancho_mm", 1000.0))
        nivel_max = max(float(d.get("nivel_maximo_mm", 1300.0)), float(d.get("nivel_mm", 1100.0)), salida)
        # alto dibujado (el escenario no lo trae): un 12 % sobre el nivel máximo, sin subir del fondo de la olla salvo que el
        # nivel máximo ya lo pase (con la caída supuesta de 900 mm, la olla de ejemplo queda 100 mm bajo el nivel máximo)
        alto = max(nivel_max, min(nivel_max * 1.12, salida + float(c.caida) - 100.0))
        self.distribuidor = Distribuidor(largo, ancho, float(d.get("talud_grados", 10.0)), alto, salida, -largo / 4)
        self.tipo_destino = d.get("tipo", "libre")
        self.nivel_fijo = float(d.get("nivel_mm", 0.0))
        self.caida = float(c.caida)
        self.z_orificio = salida + self.caida
        self.caudal_maximo = float(np.max(r.caudal)) or 1.0

    def nivel_distribuidor(self, i: int) -> float:
        """Nivel del distribuidor sobre su fondo en el instante ``i`` (mm)."""
        n = float(self.resultado.nivel_destino[i])
        if self.tipo_destino == "llenado" and np.isfinite(n):
            return n
        if self.tipo_destino == "nivel_constante":
            return self.nivel_fijo
        return 0.6 * self.distribuidor.salida_tubo                   # chorro libre: el baño queda bajo la salida del tubo

    def texto(self, i: int) -> str:
        r = self.resultado
        t, T = float(r.t[i]), float(r.t[-1])
        return (f"{int(t // 60)}:{int(t % 60):02d} de {int(T // 60)}:{int(T % 60):02d} min   ·   {r.masa[i]:.1f} t en la olla   ·   "
                f"{r.caudal[i] * 60:.2f} t/min   ·   distribuidor {self.nivel_distribuidor(i):.0f} mm")

    def dibujar(self, ax, i: int, colores: dict) -> None:
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection

        r, p, dist = self.resultado, self.perfil, self.distribuidor
        ax.clear()
        ax.computed_zorder = False
        xo, z0 = dist.x_tubo, self.z_orificio
        # distribuidor: aristas de la mitad trasera y su baño
        H = dist.alto
        esquinas = lambda z: [(-dist.medio_largo(z), 0), (-dist.medio_largo(z), dist.medio_ancho(z)),  # noqa: E731
                              (dist.medio_largo(z), dist.medio_ancho(z)), (dist.medio_largo(z), 0)]
        for z in (0.0, H):
            xs, ys = zip(*esquinas(z))
            ax.plot(xs, ys, [z] * 4, color=colores["pared"], linewidth=0.9)
        for (xa, ya), (xb, yb) in zip(esquinas(0.0), esquinas(H)):
            ax.plot([xa, xb], [ya, yb], [0, H], color=colores["pared"], linewidth=0.9)
        n = min(max(self.nivel_distribuidor(i), 0.0), H)
        if n > 1.0:
            L, W = dist.medio_largo(n), dist.medio_ancho(n)
            ax.add_collection3d(Poly3DCollection([[(-L, 0, n), (-L, W, n), (L, W, n), (L, 0, n)]], facecolor=colores["acero"],
                                                 edgecolor="none", alpha=0.95))
            ax.add_collection3d(Poly3DCollection([[(-dist.largo / 2, 0, 0), (dist.largo / 2, 0, 0), (L, 0, n), (-L, 0, n)]],
                                                 facecolor=colores["acero_corte"], edgecolor=colores["acero"], linewidth=0.6))
        ax.plot([-dist.medio_largo(0), dist.medio_largo(0)], [0, 0], [0, 0], color=colores["corte"], linewidth=1.6)
        for s in (-1, 1):
            ax.plot([s * dist.medio_largo(0), s * dist.medio_largo(H)], [0, 0], [0, H], color=colores["corte"], linewidth=1.6)
        # tubo largo y válvula
        ax.plot([xo, xo], [0, 0], [dist.salida_tubo, z0], color=colores["pared"], linewidth=5.0, solid_capstyle="butt")
        ax.plot([xo - 260, xo + 260], [0, 0], [z0, z0], color=colores["corte"], linewidth=4.0)
        q = float(r.caudal[i])
        if q > 0:
            grosor = 1.0 + 3.5 * q / self.caudal_maximo
            ax.plot([xo, xo], [0, 0], [z0, dist.salida_tubo], color=colores["acero"], linewidth=grosor)
            if n < dist.salida_tubo:
                ax.plot([xo, xo], [0, 0], [dist.salida_tubo, n], color=colores["acero"], linewidth=grosor)
        # olla: pared trasera de revolución, contorno del corte y baño
        th = np.linspace(0.0, math.pi, 24)
        Hm, TH = np.meshgrid(p.alturas, th)
        R = np.interp(Hm, p.alturas, p.radios)
        X, Y, Z = xo + R * np.cos(TH), R * np.sin(TH), z0 + Hm
        ax.plot_surface(X, Y, Z, color=colores["pared"], alpha=0.16, linewidth=0, shade=False)
        ax.plot_wireframe(X, Y, Z, rstride=4, cstride=6, color=colores["pared"], linewidth=0.45, alpha=0.6)
        for s in (-1, 1):
            ax.plot(xo + s * p.radios, np.zeros_like(p.radios), z0 + p.alturas, color=colores["corte"], linewidth=1.8)
        ax.plot([xo - p.radios[0], xo + p.radios[0]], [0, 0], [z0, z0], color=colores["corte"], linewidth=1.8)
        h = min(max(float(r.altura[i]), 0.0), p.alto)
        if h > 1.0:
            rr = p.radio(h)
            t2 = np.linspace(0.0, math.pi, 30)
            ax.add_collection3d(Poly3DCollection([[(xo + rr * math.cos(a), rr * math.sin(a), z0 + h) for a in t2]],
                                                 facecolor=colores["acero"], edgecolor="none", alpha=0.95))
            hs = np.linspace(0.0, h, 20)
            rs = np.array([p.radio(v) for v in hs])
            cara = [(xo - x, 0, z0 + z) for x, z in zip(rs, hs)] + [(xo + x, 0, z0 + z) for x, z in zip(rs[::-1], hs[::-1])]
            ax.add_collection3d(Poly3DCollection([cara], facecolor=colores["acero_corte"], edgecolor=colores["acero"], linewidth=0.6))
        # encuadre
        x_min = min(-dist.medio_largo(H), xo - p.radios.max()) - 300
        x_max = max(dist.medio_largo(H), xo + p.radios.max()) + 300
        y_max = max(dist.medio_ancho(H), p.radios.max()) + 200
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(-y_max, y_max)
        ax.set_zlim(-200, z0 + p.alto + 300)
        ax.set_box_aspect((np.ptp(ax.get_xlim()), np.ptp(ax.get_ylim()), np.ptp(ax.get_zlim())), zoom=1.35)
        ax.set_axis_off()


class EscenaHorno:
    """La escena del horno con su cavidad 3D (``vista3d``) con la misma interfaz que ``EscenaOlla``."""

    velocidad = 30

    def __init__(self, resultado, malla):
        self.resultado, self.malla, self.t = resultado, malla, resultado.t

    def texto(self, i: int) -> str:
        from . import vista3d as v3

        e, T = v3.estado_de(self.resultado, i), float(self.resultado.t[-1])
        return (f"{int(e.t // 60)}:{int(e.t % 60):02d} de {int(T // 60)}:{int(T % 60):02d} min   ·   {e.masa:.0f} t en el horno"
                f"   ·   {e.angulo:.1f}°   ·   {e.caudal * 60:.1f} t/min")

    def dibujar(self, ax, i: int, colores: dict) -> None:
        from . import vista3d as v3

        v3.dibujar(ax, self.malla, v3.estado_de(self.resultado, i), colores)
