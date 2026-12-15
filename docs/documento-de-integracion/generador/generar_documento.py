"""Genera el documento de integración de TapFlow con la plantilla de Word del repositorio.

Uso, desde la raíz del repositorio::

    python docs/documento-de-integracion/generador/generar_documento.py

Escribe `docs/documento-de-integracion/TapFlow_documento_de_integracion.docx`. Los campos (índice) se actualizan en Word
con «Actualizar campo». Las cifras de las tablas salen de los ejemplos del repositorio (`python vaciado.py --tiempo` y
`python vaciado.py --consola`).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx.oxml.ns import qn
from docx.shared import Pt

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "docs" / "plantillas"))
from plantilla_word import Documento  # noqa: E402

FIG = RAIZ / "docs" / "figuras"
SALIDA = RAIZ / "docs" / "documento-de-integracion" / "TapFlow_documento_de_integracion.docx"
W = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'


# ---------------------------------------------------------------- ecuaciones (OMML)
def _r(t: str) -> str:
    return f"<m:r><m:t xml:space='preserve'>{t}</m:t></m:r>"


def _sub(base: str, sub: str) -> str:
    return f"<m:sSub><m:e>{_r(base)}</m:e><m:sub>{_r(sub)}</m:sub></m:sSub>"


def _frac(num: str, den: str) -> str:
    return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"


def _raiz(x: str) -> str:
    return f"<m:rad><m:radPr><m:degHide m:val='1'/></m:radPr><m:deg/><m:e>{x}</m:e></m:rad>"


def _om(*partes: str) -> str:
    return "<m:oMath>" + "".join(partes) + "</m:oMath>"


EC1 = _om(_frac(_r("dM"), _r("dt")), _r(" = "), _sub("Q", "ent"), _r(" − "), _sub("Q", "sal"))
EC2 = _om(_r("Q = ρ · "), _sub("C", "d"), _r(" · "), _sub("f", "A"), _r(" · A · "), _raiz(_r("2 · g · H")))
EC3 = _om(_r("v = "), _raiz(_frac(_r("2 · g · H"), _r("1 + K + f · L / D"))))
EC4 = _om(_r("t = "), _frac(_sub("A", "s"), _sub("C", "d") + _r(" · ") + _sub("f", "A") + _r(" · a")),
          _r(" · "), _raiz(_frac(_r("2"), _r("g"))), _r(" · ("), _raiz(_sub("H", "0")), _r(" − "), _raiz(_sub("H", "f")), _r(")"))
EC5 = _om(_sub("f", "A"), _r(" = "), _frac(_r("2"), _r("π")), _r(" · [arccos(x) − x · "), _raiz(_r("1 − x²")), _r("],  x = e / D"))
EC6 = _om(_r("H = h(M) + "), _sub("h", "caída"), _r(" − "), _sub("h", "contra"))


class DocumentoTapFlow(Documento):
    """Añade la marca `código` (fuente monoespaciada) al texto en línea."""

    def _runs(self, p, texto: str, **fmt) -> None:
        for i, trozo in enumerate(re.split(r"`([^`]+)`", texto)):
            if i % 2 == 0:
                super()._runs(p, trozo, **fmt)
            else:
                r = p.add_run(trozo)
                r.font.name = "Consolas"
                rf = r._r.get_or_add_rPr().get_or_add_rFonts()
                rf.set(qn("w:hAnsi"), "Consolas"); rf.set(qn("w:cs"), "Consolas")
                r.font.size = Pt(fmt.get("size") or 9)


def construir() -> Path:
    d = DocumentoTapFlow(fecha="Diciembre 2026", area="T&P Refractarios")
    d.portada(
        "TapFlow: tiempo de vaciado del horno de arco eléctrico y de la olla",
        "Versión 0.2",
        datos=[
            ("Proyecto", "Estimación del tiempo de vaciado del acero líquido del horno de arco eléctrico (EAF) a la olla y de la "
                         "olla al distribuidor (tundish), con las ecuaciones de flujo (programa **TapFlow**)"),
            ("Versión", "TapFlow 0.2.0-preliminar"),
            ("Etapa", "Cálculo directo con las variables del usuario y cálculo detallado del horno con su cavidad tridimensional, "
                      "verificados contra soluciones analíticas y contra el cálculo teórico del proveedor de refractarios. "
                      "Sin validación con tiempos de vaciado medidos."),
            ("Relación", "El motor geométrico del horno procede de LWD-EAF; la regla geométrica de la olla, del Ladle Wear "
                         "Diagnosis (LWD), y la relación de abertura de la válvula, del modelo de desgaste de la válvula "
                         "deslizante (SGW)."),
        ],
        resumen=[
            "TapFlow es un programa escrito en Python que estima el tiempo que tarda un recipiente de acero líquido en vaciar su "
            "contenido. El alcance actual comprende dos escenarios: del horno de arco eléctrico (EAF) a la olla, por la piquera "
            "excéntrica de fondo (EBT), y de la olla al distribuidor (tundish), por la válvula deslizante. El cálculo se basa en "
            "el balance de masa, la ecuación de Bernoulli y la ley de Torricelli, con las pérdidas del canal.",
            "El programa ofrece dos formas de cálculo. En el cálculo directo, el usuario define el tonelaje, la altura "
            "metalostática, la forma del recipiente, el área de paso y las pérdidas. En el cálculo detallado del horno, el nivel "
            "del baño se obtiene de la cavidad tridimensional construida con el plano del horno, del ángulo de basculado y de los "
            "límites del panel refrigerado.",
            "El modelo reproduce el estudio de vaciado que el proveedor de refractarios incluyó en el plano del horno de Pesquería "
            "con una diferencia de 0.5 % en el tiempo total. Sin embargo, ningún parámetro hidráulico se ha contrastado con "
            "tiempos medidos en planta. Por ello, los resultados constituyen escenarios y no pronósticos.",
        ],
    )
    d.contenido()

    # ------------------------------------------------------------------ 1
    d.seccion("Objetivo y alcance")
    d.subseccion("Objetivo general")
    d.parrafo("El objetivo es disponer de un programa que estime el tiempo de vaciado de un recipiente de acero líquido con las "
              "ecuaciones de flujo y que se refine a medida que se disponga de datos de planta. El programa debe ser un "
              "ejecutable con interfaz, utilizable en un equipo sin Python, y a la vez una biblioteca de cálculo cuyo núcleo no "
              "dependa de la ventana.")
    d.subseccion("Objetivos específicos")
    d.parrafo("El trabajo se organiza en fases, de modo que cada una entregue un resultado utilizable. La Tabla 1 resume su "
              "contenido y su estado.")
    d.tabla(["Fase", "Contenido", "Estado"], [
        ["0", "Análisis del estudio del proveedor y reproducción de su cálculo", "Hecha"],
        ["1", "Modelo del horno: nivel por masa y ángulo, hidráulica del canal, basculado e integración en el tiempo", "Hecha"],
        ["2", "Aplicación con ventana, exportación a Excel, PDF y CSV, y ejecutable", "Hecha"],
        ["3", "Mapas del horno, olla con válvula deslizante, distribuidor, moldes y secuencia de ollas",
         "Hecha, con datos supuestos fuera del horno y de la olla"],
        ["4", "Interfaz Qt con tarjetas, estado de cada dato, recálculo en vivo y ajuste a 1 280 × 720",
         "Hecha; falta la prueba en un escritorio de Windows"],
        ["4b", "Cálculo directo con las variables del usuario y alcance de dos escenarios", "Hecha"],
        ["5", "Datos de planta: tiempos de vaciado medidos, diámetros, geometría del distribuidor y de la máquina",
         "Pendiente de datos"],
        ["6", "Calibración de los coeficientes de descarga y de la ley de crecimiento de la piquera", "Pendiente de la fase 5"],
        ["7", "Otras plantas y un horno con canal de vaciado (OBT)", "Pendiente de datos"],
        ["8", "Vórtice y arrastre de escoria, temperatura del acero y plan de basculado con restricciones de proceso",
         "Propuesta"],
    ], anchos=[900, 6000, 3022], titulo="Fases del proyecto y su estado")
    d.subseccion("Alcance del modelo")
    d.parrafo("El programa entrega, para cada escenario, la evolución en el tiempo de la masa de acero, de la carga y del caudal, "
              "junto con los avisos de operación.")
    d.lista([
        "**Horno a olla:** tiempo de vaciado con las variables del usuario o con la cavidad del horno; en este último caso, "
        "tiempo con una forma de basculado dada, a cada ángulo fijo y a lo largo de la vida de la piquera, y límites por ángulo.",
        "**Olla a distribuidor:** tiempo de vaciado de la olla de una planta o de un recipiente definido por el usuario, con "
        "una abertura de válvula dada y con el distribuidor a nivel constante, llenándose o sin contrapresión.",
        "**Etapa posterior:** el vaciado del distribuidor a los moldes, con la demanda de la máquina, las buzas sumergidas, el "
        "control de nivel y la secuencia de ollas, se conserva en el código y se ejecuta por consola, pero no forma parte de "
        "la ventana.",
    ])

    # ------------------------------------------------------------------ 2
    d.seccion("Justificación")
    d.parrafo("El tiempo de vaciado del horno condiciona la duración de la colada y la temperatura con que el acero llega a la "
              "olla. Depende del ángulo de inclinación, porque éste fija la carga de acero sobre la piquera, y del diámetro del "
              "canal, que crece con las coladas. Conocer esa relación permite planear el basculado y anticipar el cambio de "
              "piquera.")
    d.parrafo("En la olla, el tiempo de vaciado depende de la abertura de la válvula deslizante, de su diámetro y de la "
              "contrapresión del distribuidor. Esa relación determina si la válvula alcanza la demanda de la máquina de colada "
              "continua durante toda la colada.")
    d.parrafo("El proveedor de refractarios entregó para el horno de Pesquería un estudio teórico del vaciado por escalones de "
              "ángulo. El presente proyecto reconstruye ese cálculo, lo extiende a un modelo continuo en el tiempo y lo prolonga "
              "a la olla y al distribuidor. Dado que los datos de planta se incorporarán gradualmente, el programa permite "
              "describir un recipiente con pocas variables y refinar después su descripción.")

    # ------------------------------------------------------------------ 3
    d.seccion("Fundamentos del modelo")
    d.parrafo("Este apartado describe el principio común a los escenarios y las particularidades de cada uno.")
    d.subseccion("Balance de masa y caudal por un orificio")
    d.parrafo("Para un recipiente de masa M que recibe un caudal Q_{ent} y entrega un caudal Q_{sal}, el balance de masa es:")
    d.ecuacion(EC1, "1")
    d.parrafo("El horno y la olla sólo entregan; el distribuidor recibe de la olla y entrega a los moldes. El caudal por un "
              "orificio se obtiene de la ecuación de energía entre la superficie libre y la salida:")
    d.ecuacion(EC2, "2")
    d.tabla(["Símbolo", "Significado"], [
        ["ρ", "Densidad del acero líquido"],
        ["C_{d}", "Coeficiente de descarga, que agrupa las pérdidas"],
        ["f_{A}", "Fracción de área abierta (1 sin válvula)"],
        ["A", "Área del orificio"],
        ["H", "Carga: altura de la superficie libre sobre la salida, descontada la contrapresión del recipiente de destino"],
    ], anchos=[1800, 8122], titulo="Símbolos de la ecuación (2)")
    d.parrafo("Cuando las pérdidas se conocen por separado, la velocidad en el canal se escribe con la expresión siguiente, "
              "donde K es la pérdida de entrada y f el factor de fricción de Darcy del canal de largo L y diámetro D, obtenido "
              "con la ecuación de Swamee y Jain:")
    d.ecuacion(EC3, "3")
    d.subseccion("Cálculo directo")
    d.parrafo("El cálculo directo describe el recipiente sin su geometría de planta. Con un tonelaje M₀ sobre el orificio "
              "(tonelaje inicial menos el talón) y una altura metalostática inicial H₀ sobre el orificio, el recipiente se "
              "representa de una de dos formas:")
    d.lista([
        "**Prismático:** el área de la superficie libre es constante, A_{s} = M₀ / (ρ · H₀). Es el caso de la ley de Torricelli.",
        "**Troncocónico:** el diámetro varía linealmente con la altura, con una relación fija entre el diámetro del fondo y el de "
        "la superficie; el diámetro de la superficie se obtiene del volumen del tronco de cono.",
    ])
    d.parrafo("La carga motriz es la altura del acero sobre el orificio más la caída, menos la contrapresión:")
    d.ecuacion(EC6, "4")
    d.parrafo("La caída es el tramo vertical que el chorro recorre lleno por debajo del orificio y la contrapresión, la altura "
              "del acero del recipiente de destino sobre la salida. Con un recipiente prismático, coeficiente de descarga "
              "constante y contrapresión constante, el tiempo tiene solución cerrada:")
    d.ecuacion(EC4, "5")
    d.parrafo("El programa muestra esta solución junto al resultado del integrador numérico como comprobación. El área de paso "
              "puede darse por el diámetro o por el área; en el segundo caso se usa el diámetro del círculo de igual área para "
              "la fricción.")
    d.subseccion("Horno")
    d.lista([
        "**Nivel del baño:** la altura del acero sobre la boca de la piquera se obtiene de la cavidad tridimensional del horno, "
        "cortada por el plano inclinado de la superficie libre, para cada masa y cada ángulo.",
        "**Carga sobre la piquera:** se mide desde la boca, como en el estudio del proveedor, o desde la salida del canal, "
        "sumando su caída vertical con el canal lleno. En el primer caso el coeficiente de descarga absorbe la diferencia "
        "entre ambas referencias.",
        "**Basculado:** el ángulo sigue una de tres formas: escalones fijos, ángulo fijo o el mayor ángulo que deja 300 mm entre "
        "el baño y el panel refrigerado. Esta última es la más rápida posible con esa restricción, porque a mayor ángulo hay más "
        "acero sobre la piquera. El ángulo sigue al objetivo con una velocidad máxima de basculado.",
        "**Límites por ángulo:** la carga segura (baño a 300 mm del panel refrigerado), la carga mínima (altura mínima de acero "
        "sobre la boca, por debajo de la cual se arrastra escoria) y el acero que no puede salir.",
    ])
    d.subseccion("Olla y válvula deslizante")
    d.parrafo("La coraza de la olla es un tronco de cono; la cara caliente es la coraza menos el aislante, la capa de seguridad "
              "y el espesor de trabajo de cada hilada. Es la misma regla del LWD, de modo que los niveles de ambos programas "
              "coinciden. La carga sobre la válvula es la altura del acero en la olla más la caída desde el piso hasta la salida "
              "del tubo largo, menos la altura del acero del distribuidor sobre esa salida.")
    d.parrafo("La válvula deslizante se representa como dos orificios circulares de diámetro D desplazados una distancia e, que "
              "dejan abierta la fracción siguiente, empleada también por el modelo de desgaste de la válvula deslizante (SGW):")
    d.ecuacion(EC5, "6")
    d.parrafo("El distribuidor fija la contrapresión de tres formas: a nivel constante, llenándose (recibe el acero sin "
              "entregar) o sin contrapresión (chorro libre). Si los niveles se igualan, el vaciado se detiene y se avisa.")
    d.subseccion("Distribuidor y moldes")
    d.parrafo("El distribuidor es un prisma de fondo rectangular con paredes en talud. La demanda de los moldes la fija la "
              "velocidad de colada, el número de líneas y la sección del producto; cada buza sumergida limita el caudal con la "
              "ec. (2). La válvula de la olla entrega la demanda de los moldes más una corrección proporcional al error de "
              "nivel del distribuidor, sin exceder la válvula abierta del todo. Esta etapa pertenece a la fase posterior y se "
              "ejecuta sólo por consola.")
    d.subseccion("Integración numérica")
    d.parrafo("El sistema se integra con el método de Heun, de segundo orden, con paso fijo de 0.25 s en el horno y de 1 s en "
              "la máquina de colada continua. El último paso se acorta para terminar exactamente en la masa objetivo.")

    # ------------------------------------------------------------------ 4
    d.seccion("Desarrollo y resultados")
    d.parrafo("Este apartado describe el análisis del estudio del proveedor, la verificación del modelo y los resultados para "
              "la planta de Pesquería.")
    d.subseccion("Estudio del proveedor")
    d.parrafo("El plano AV00025170 del horno de Pesquería contiene un estudio teórico del vaciado de 300 t (de 450 t a 150 t) en "
              "cinco escalones de ángulo (2°, 5°, 8°, 11° y 15°), con el revestimiento nuevo y gastado. Para cada escalón, el "
              "proveedor promedia dos niveles del baño medidos desde el centro de la boca de la piquera y calcula el caudal con "
              "la ley de Torricelli y un coeficiente de descarga de 0.731 (revestimiento nuevo) o 0.741 (gastado). La suma de "
              "los tiempos es de 411.5 s y 413.8 s, respectivamente.")
    d.parrafo("Las curvas de carga segura y de carga mínima del estudio (Figura 1) se reproducen con el baño a 300 mm del panel "
              "refrigerado y con 700 mm de acero sobre la boca de la piquera. El segundo criterio no figura en el plano y se "
              "dedujo del ajuste.")
    d.figura(FIG / "vaciado_ebt_pesqueria_curvas.png", 15.5,
             "Reproducción de las curvas de carga segura y de carga mínima del estudio del proveedor, con revestimiento nuevo "
             "y gastado")
    d.subseccion("Verificación")
    d.parrafo("La Tabla 3 reúne las comprobaciones del modelo. Reproducir el estudio del proveedor comprueba que el modelo "
              "efectúa correctamente la misma cuenta, pero no que ésta represente el vaciado real.")
    d.tabla(["Comprobación", "Resultado"], [
        ["Recipiente prismático contra la solución de Torricelli", "Igual a una parte en 100 000"],
        ["Paso de tiempo de 2 s contra 0.1 s", "Diferencia menor que 0.1 %"],
        ["Estudio del proveedor, revestimiento nuevo", "413.4 s contra 411.5 s (+0.5 %)"],
        ["Estudio del proveedor, revestimiento gastado", "408.0 s contra 413.8 s (−1.4 %)"],
        ["Olla de Pesquería contra las marcas de su plano", "304.1 t a la cota de 300 t; 257.6 t a la de 255 t"],
        ["Olla cilíndrica con la válvula abierta contra Torricelli", "Diferencia de 0.2 %"],
        ["Volumen del distribuidor, forma cerrada contra integración numérica", "Igual a una parte en un millón"],
        ["Conservación de la masa en la secuencia de ollas", "Diferencia menor que 1 %"],
        ["Mapa por vida de la piquera contra el cálculo de cada colada", "Diferencia de 0.2 %"],
        ["Cálculo directo prismático contra la solución cerrada, con caída, contrapresión y válvula",
         "Igual a una parte en 10 000"],
        ["Cálculo directo de la olla de Pesquería contra el vaciado de la olla del módulo de colada continua",
         "4 664 s contra 4 664 s"],
    ], anchos=[6300, 3622], titulo="Comprobaciones del modelo")
    d.subseccion("Cálculo directo del horno")
    d.parrafo("La Tabla 4 muestra el vaciado de 300 t (de 450 t a 150 t) del horno de Pesquería con el cálculo directo. El "
              "recipiente prismático se obtiene con la altura y el talón derivados de la cavidad a 0°. Un baño troncocónico "
              "reduce el tiempo en 10 % respecto del prismático y un canal de 240 mm, en 31 %. Con las pérdidas del canal "
              "tomadas de la bibliografía y la carga medida hasta la salida, el caudal medio resulta un 110 % mayor que con el "
              "coeficiente del proveedor. Ambas descripciones no pueden ser ciertas a la vez; sólo los tiempos medidos "
              "permitirán decidir.")
    d.tabla(["Escenario", "Tiempo, s", "Caudal medio, t/min"], [
        ["Prismático, Ø200 mm, C_{d} 0.731", "622", "28.9"],
        ["Troncocónico, relación fondo/superficie 0.6", "559", "32.2"],
        ["Piquera gastada, Ø240 mm", "432", "41.6"],
        ["Pérdidas explícitas y carga hasta la salida del canal", "296", "60.7"],
        ["Área de paso de 400 cm² (Ø equivalente 225.7 mm)", "489", "36.8"],
    ], anchos=[6100, 1700, 2122], titulo="Cálculo directo del horno de Pesquería, de 450 t a 150 t")
    d.figura(RAIZ / "docs" / "historial" / "ventana-tablero" / "horno_1440x880.png", 15.5,
             "Ventana de TapFlow con el escenario horno a olla en cálculo directo")
    d.subseccion("Cálculo detallado del horno")
    d.parrafo("La Tabla 5 resume el vaciado con la cavidad tridimensional y distintas formas de bascular. El basculado "
              "continuo hasta lo que permite el panel refrigerado reduce el tiempo en 27 s (6.5 %) respecto de los cinco "
              "escalones del proveedor sin acercar el baño al panel. El diámetro del canal es la variable de mayor efecto: de "
              "200 mm a 240 mm el tiempo disminuye 31 %.")
    d.tabla(["Escenario", "Tiempo, s", "Caudal medio, t/min"], [
        ["Escalones del proveedor, basculado instantáneo", "413", "43.5"],
        ["Mismos escalones, basculado a 1 °/s", "414", "43.5"],
        ["Basculado continuo hasta lo que permite el panel", "386", "46.6"],
        ["Igual, con el canal de 240 mm", "268", "67.1"],
        ["Igual, con pérdidas explícitas y carga hasta la salida", "255", "70.6"],
        ["Escalones del proveedor, revestimiento gastado", "408", "44.1"],
    ], anchos=[6100, 1700, 2122], titulo="Vaciado del horno de Pesquería con la cavidad 3D, de 450 t a 150 t")
    d.subseccion("Comparación entre el cálculo directo y el detallado")
    d.parrafo("Las dos formas de cálculo del horno emplean la misma ecuación del caudal por el orificio (ec. (2)). La diferencia "
              "está en cómo se obtiene, en cada instante, la altura del acero sobre la boca de la piquera, que fija la carga "
              "motriz.")
    d.lista([
        "**Cálculo directo:** el horno se representa como un recipiente simple, prismático (área de la superficie libre "
        "constante) o troncocónico, dimensionado con el tonelaje, la altura metalostática inicial y el talón bajo la piquera. "
        "El horno permanece vertical durante toda la colada. El cálculo tarda milisegundos y, con el recipiente prismático, "
        "tiene solución cerrada (ley de Torricelli), que el programa muestra como comprobación. Sirve para estimaciones "
        "rápidas, para comparar diámetros o coeficientes de descarga y para estudiar un horno sin plano.",
        "**Cálculo detallado:** el nivel del baño se obtiene de la cavidad tridimensional del horno, construida con su plano en "
        "capas de 10 mm, para cada masa y cada ángulo. El horno bascula según la forma elegida (escalones, ángulo fijo o el "
        "mayor ángulo que permite el panel refrigerado). Además, el cálculo entrega la carga segura, la carga mínima y el acero "
        "que no puede salir, y admite el desgaste del revestimiento y la capa de escoria. Sirve para reproducir una colada de "
        "una planta concreta.",
    ])
    d.parrafo("En el horno de Pesquería, de 450 t a 150 t, con la piquera de 200 mm y C_{d} = 0.731, el cálculo directo con el "
              "recipiente prismático da 622 s (Tabla 4), y el detallado con el horno fijo a 0°, 613.5 s. En consecuencia, sin "
              "basculado la simplificación del prisma introduce una diferencia inferior a 2 %. Sin embargo, con el basculado "
              "continuo hasta lo que permite el panel, el cálculo detallado da 386 s (Tabla 5), un 38 % menos: al inclinar el "
              "horno, el acero se concentra sobre la piquera y la carga motriz aumenta. Por ello, la diferencia principal entre "
              "las dos formas de cálculo procede del basculado, que sólo representa el cálculo detallado.")
    d.parrafo("Cabe mencionar que ninguna de las dos formas está validada con tiempos de vaciado medidos. Ambas dependen del "
              "mismo coeficiente de descarga, que es el parámetro que falta calibrar con datos de planta.")
    d.subseccion("Olla y distribuidor")
    d.parrafo("La geometría de la olla de Pesquería (300 t) procede de su plano a través del LWD y el modelo reproduce sus "
              "marcas de llenado con una diferencia de 1.4 %. La Tabla 6 reúne seis casos de vaciado de la olla. Una válvula de "
              "80 mm vacía la olla en 37 min, frente a 78 min con 55 mm; con la abertura al 60 % el tiempo es de 73 min. Sin "
              "contrapresión (chorro libre), la carga inicial aumenta de 3 747 mm a 4 547 mm y el tiempo disminuye a 58 min.")
    d.tabla(["Escenario", "Tiempo, s", "Tiempo, min", "Carga inicial, mm"], [
        ["Válvula de 55 mm, distribuidor a nivel constante", "4 664", "77.7", "3 747"],
        ["Válvula de 80 mm", "2 205", "36.7", "3 747"],
        ["Válvula de 80 mm abierta al 60 %", "4 369", "72.8", "3 747"],
        ["Olla de 300 t y 3 600 mm definida por el usuario, válvula de 55 mm", "4 699", "78.3", "3 700"],
        ["Chorro libre, válvula de 55 mm", "3 492", "58.2", "4 547"],
        ["Llenado del distribuidor sin salida a moldes, válvula de 80 mm (57 t)", "530", "8.8", "1 665"],
    ], anchos=[5600, 1300, 1400, 1622], titulo="Vaciado de la olla de Pesquería, 300 t")
    d.figura(RAIZ / "docs" / "historial" / "ventana-tablero" / "olla_1440x880.png", 15.5,
             "Ventana de TapFlow con el escenario olla a distribuidor")
    d.subseccion("Datos y su procedencia")
    d.parrafo("Cada valor lleva su estado en el archivo de datos, en la ventana (con una marca y un color por estado) y en los "
              "reportes. La Tabla 7 distingue los valores que proceden de planos de los que son supuestos o de ejemplo.")
    d.tabla(["Dato", "Valor", "Estado"], [
        ["Cavidad del horno", "Plano CS128936", "Medido a escala, calibrado con las marcas del plano"],
        ["Piquera del horno", "Ø200 mm; largo 1 359 mm", "Cota y medido a escala (plano AV00025170)"],
        ["Coeficiente de descarga del horno", "0.731", "Implícito en el estudio del proveedor, sin validar"],
        ["Geometría de la olla", "Plano CS129722 (300 t)", "Heredado del LWD, sin verificar en este proyecto"],
        ["Válvula de la olla", "Ø55 mm; C_{d} 0.75", "Tomado del SGW (otra olla): supuesto"],
        ["Caída hasta la salida del tubo; remanente", "900 mm; 3 t", "Supuesto"],
        ["Densidad del acero líquido", "6.90 t/m³ (plano); 7.0 t/m³ si el escenario no la trae", "Cota del plano; supuesto"],
        ["Distribuidor", "7 000 × 1 000 mm; niveles 500, 1 100 y 1 300 mm", "Ejemplo"],
        ["Moldes", "Una línea de 1 600 × 250 mm a 1.2 m/min; buza de Ø80 mm", "Ejemplo"],
    ], anchos=[2900, 3700, 3322], titulo="Procedencia de los datos de Pesquería")
    d.subseccion("Límites del modelo")
    d.lista([
        "**Validación:** ninguna cifra se ha contrastado con tiempos medidos en planta.",
        "**Flujo:** el canal se supone lleno y el chorro libre; no se representan el vórtice ni la entrada de aire.",
        "**Escoria:** el arrastre sólo se señala; no se calcula cuánta escoria pasa.",
        "**Desgaste de los orificios:** el diámetro es constante dentro de una colada; su crecimiento entre coladas sólo se "
        "estudia con una tasa supuesta.",
        "**Control:** el control de nivel del distribuidor es proporcional e ideal, sin retardo ni banda muerta.",
        "**Temperatura:** no se considera la temperatura del acero ni la solidificación en los orificios.",
    ])
    d.subseccion("Trabajo pendiente")
    d.parrafo("La Tabla 8 lista los datos de planta que permitirían pasar de escenarios a estimaciones calibradas.")
    d.tabla(["Dato", "Uso"], [
        ["Tiempos de vaciado del horno por colada, con el peso vaciado y la edad de la piquera", "Calibrar la hidráulica del horno"],
        ["Diámetro de la piquera nueva y al cambiarla", "Ley de crecimiento del canal"],
        ["Secuencia real de basculado y velocidad mecánica del horno", "Forma de bascular y su límite"],
        ["Diámetro y carrera de la válvula de la olla; caída hasta la salida del tubo", "Válvula de la olla"],
        ["Serie de peso de la olla durante la colada", "Coeficiente de descarga de la válvula"],
        ["Geometría y niveles del distribuidor", "Distribuidor"],
    ], anchos=[6300, 3622], titulo="Datos de planta necesarios")
    d.parrafo("Además, la interfaz y el ejecutable deben probarse en un escritorio de Windows, con escalado de 125 % a 200 %.")

    # ------------------------------------------------------------------ 5
    d.seccion("Descripción del código")
    d.subseccion("Organización")
    d.parrafo("El código se organiza en capas separadas: el cálculo no importa Qt, y la geometría y los datos de planta viven en "
              "archivos, no en el código. La Tabla 9 resume los módulos del paquete `modelo_vaciado`.")
    d.tabla(["Módulo", "Contenido"], [
        ["`flujo.py`, `escenarios.py`", "Cálculo directo con las variables del usuario y los dos escenarios"],
        ["`horno3d/`", "Motor geométrico de la cavidad del horno (copia de LWD-EAF, con su procedencia)"],
        ["`tabla.py`, `hidraulica.py`, `basculado.py`, `simulacion.py`", "Tabla masa–ángulo–nivel, hidráulica del canal, formas de basculado e integración"],
        ["`mapa.py`", "Tiempo por ángulo fijo y por vida de la piquera, y límites del panel"],
        ["`olla.py`, `valvula.py`, `artesa.py`", "Olla con la regla del LWD, válvula deslizante y distribuidor con moldes"],
        ["`colada_continua.py`", "Secuencia olla, distribuidor y moldes (sólo por consola)"],
        ["`reporte.py`, `reporte_tiempo.py`, `reporte_colada.py`", "Texto, CSV, Excel y PDF"],
        ["`ventana.py`, `ventana_colada.py`, `interfaz/`", "Ventana de PySide6, tema y componentes"],
    ], anchos=[4200, 5722], titulo="Módulos del paquete", letra=9)
    d.subseccion("Datos y escenarios")
    d.parrafo("La geometría de cada planta está en `datos/plantas/` (Pesquería, Colombia, Danieli, Fuchs, Largos Norte, Puebla y "
              "Siderca); los datos del vaciado, en `datos/vaciado/`, y la transcripción del estudio del proveedor, en "
              "`datos/estudios/`. Un escenario es un archivo JSON con el formato `modelo_vaciado.escenario/1`; el repositorio "
              "incluye ejemplos para el horno con cavidad, el cálculo directo del horno, la olla y el distribuidor con moldes.")
    d.subseccion("Interfaz")
    d.parrafo("La ventana de TapFlow usa Qt (PySide6) con Matplotlib. Presenta mm, m, t, s y min, en español, y muestra con una marca "
              "y un color el estado de cada dato. Recalcula en vivo, ofrece las pestañas Vaciado, Esquema, Sensibilidad y "
              "Comparar, y exporta a Excel, PDF y CSV. Con los dos escenarios en la barra superior, abre en 0.7 s y se ajusta a "
              "1 280 × 720.")
    d.subseccion("Uso")
    d.tabla(["Orden", "Función"], [
        ["`python vaciado.py`", "Abre la ventana"],
        ["`python vaciado.py escenario.json`", "Abre la ventana con ese escenario"],
        ["`python vaciado.py --tiempo [a.json]`", "Cálculo directo de los dos escenarios, en texto"],
        ["`python vaciado.py --consola`", "Horno con cavidad 3D, sin ventana: CSV y figura"],
        ["`python vaciado.py --curvas pesqueria`", "Toneladas límite por ángulo del horno"],
        ["`python vaciado.py --colada [a.json]`", "Secuencia olla, distribuidor y moldes"],
        ["`python empaquetado/construir.py`", "Ejecutable sin Python (`dist/TapFlow/`)"],
    ], anchos=[4600, 5322], titulo="Órdenes principales")
    d.subseccion("Pruebas")
    d.parrafo("Las pruebas están en `verificacion/` y se ejecutan con `python -m pytest verificacion -q -p no:cacheprovider`. "
              "Cubren el cálculo directo contra la solución de Torricelli, la reproducción del estudio del proveedor, la olla, el "
              "distribuidor, la secuencia de ollas, los reportes y la ventana. En la última ejecución documentada del repositorio "
              "(Linux, PySide6 sin pantalla) pasaron las 45 pruebas.")

    # ------------------------------------------------------------------ 6
    d.referencias([
        "Plano del horno: Magnesita, plano CS128936 rev. B01, horno de Pesquería.",
        "Estudio de vaciado: Magnesita, plano AV00025170 rev. A (estado «for approval»), estudio teórico del vaciado por la piquera.",
        "Plano de la olla: RHI Magnesita, plano CS129722 rev. A05 (estado «for approval»), olla de Pesquería, a través de los datos del LWD.",
        "Programa LWD: Ladle Wear Diagnosis, datos de las ollas medidos de sus planos.",
        "Modelo SGW: modelo de desgaste de la válvula deslizante, relación de la fracción abierta y valores de la válvula LG22L.",
        "Programa LWD-EAF: cavidad del horno, archivos de planta y componentes de la interfaz.",
    ])
    d.guardar(SALIDA)
    return SALIDA


if __name__ == "__main__":
    print(construir())
