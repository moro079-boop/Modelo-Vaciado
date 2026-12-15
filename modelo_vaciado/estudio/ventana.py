"""La ventana de TapFlow, «Estudio»: las gráficas ocupan el centro y casi toda la ventana.

Acomodo, de arriba abajo y de izquierda a derecha:

- **Cinta** (como en las aplicaciones de oficina): pestañas Inicio, Análisis, Vista y Ayuda, con grupos de comandos; se pliega
  con un doble clic o Ctrl+F1. A la derecha, la búsqueda de comandos (Ctrl+K).
- **Lectura**: una sola línea con la vista activa y las cuatro cifras del resultado.
- **Riel** de vistas (izquierda): Horno → olla, Horno 3D y Olla → distribuidor.
- **Lienzo** (centro): las gráficas de la vista, con sus pestañas abajo, como las hojas de un libro de cálculo.
- **Paneles acoplados** (derecha, como en las aplicaciones de diseño): «Propiedades» (los datos, en secciones plegables, con
  rótulos que se arrastran para cambiar el valor) y «Resultado». Se mueven, se desacoplan y se cierran; «Vista → Restablecer el
  espacio de trabajo» los devuelve a su sitio.
- **Barra de estado** con el tema (oscuro o claro) y la ayuda de lo que está bajo el puntero.

El cálculo y las páginas están en ``ventana_tiempo.PaginaTiempo`` y ``ventana.PaginaHorno``: esta ventana reparte sus partes.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QSettings, QStringListModel, Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QApplication, QButtonGroup, QCompleter, QDockWidget, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
                               QMessageBox, QStackedWidget, QToolButton, QVBoxLayout, QWidget)

from .. import VERSION_MODELO
from .. import escenarios as es
from ..interfaz import tema, tema_qt
from ..reporte_tiempo import AVISO
from ..ventana import FORMATO_ESCENARIO, NOMBRE_APP, Lienzo, PaginaHorno, aplicacion_qt, indicadores_de, precalentar
from ..ventana_tiempo import PaginaTiempo
from . import iconos, temas
from .cinta import Cinta, accion

VISTAS = (("horno", "Horno\n→ olla", "horno", "Horno (EAF) → olla: cálculo directo con tonelaje, altura metalostática y área de paso"),
          ("horno3d", "Horno 3D", "cubo", "Horno (EAF) → olla con la cavidad 3D de la planta, el basculado y los límites del panel"),
          ("olla", "Olla →\ndistrib.", "olla", "Olla → distribuidor: válvula deslizante y contrapresión del distribuidor"))
NOMBRE_VISTA = {"horno": "Horno (EAF) → olla", "horno3d": "Horno (EAF) → olla · cavidad 3D", "olla": "Olla → distribuidor"}
AJUSTES = (NOMBRE_APP, f"{NOMBRE_APP}-estudio")     # el nombre de los ajustes guardados no cambia


class _Plegable(QObject):
    """Un clic en el encabezado de una sección de «Propiedades» la pliega o la despliega."""

    def __init__(self, encabezado: QLabel, cuerpo: QWidget):
        super().__init__(encabezado)
        self.encabezado, self.cuerpo = encabezado, cuerpo
        self.titulo = encabezado.text().capitalize()
        encabezado.setCursor(Qt.CursorShape.PointingHandCursor)
        encabezado.installEventFilter(self)
        self._pintar()

    def _pintar(self):
        self.encabezado.setText(("▾  " if self.cuerpo.isVisible() or not self.cuerpo.isHidden() else "▸  ") + self.titulo)

    def eventFilter(self, objeto, evento):
        if evento.type() == QEvent.Type.MouseButtonRelease:
            self.cuerpo.setHidden(not self.cuerpo.isHidden())
            self._pintar()
            return True
        return False


class VentanaEstudio(QMainWindow):
    def __init__(self, ruta_escenario: Path | str | None = None, nombre_tema: str = "oscuro"):
        super().__init__()
        self.nombre_tema = nombre_tema
        self.setWindowTitle(f"{NOMBRE_APP} {VERSION_MODELO}")
        self.icono_app = iconos.icono("reloj")
        self.icono_cargado = not self.icono_app.isNull()
        self.setWindowIcon(self.icono_app)
        self.paginas: dict = {}
        self._indices: dict[str, int] = {}
        self._clave = None

        e, vista = None, "horno"
        if ruta_escenario:
            e = es.abrir(ruta_escenario)
            if e.get("formato") == "lwd_eaf.vaciado.colada/1":
                raise ValueError("Los escenarios de la secuencia olla → distribuidor → moldes quedan fuera del alcance de la "
                                 "ventana; se corren con «python vaciado.py --colada».")
            vista = "horno3d" if e.get("formato") == FORMATO_ESCENARIO else ("olla" if e.get("tipo") == "olla_distribuidor" else "horno")
        self._ruta_3d = ruta_escenario if vista == "horno3d" else None

        # centro: riel y lienzo
        centro = QWidget()
        centro.setObjectName("Fondo")
        h = QHBoxLayout(centro)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        h.addWidget(self._armar_riel())
        self.lienzo = QStackedWidget()
        h.addWidget(self.lienzo, 1)
        self.setCentralWidget(centro)

        # paneles acoplados
        self.pila_datos, self.pila_resultado = QStackedWidget(), QStackedWidget()
        self.panel_datos = self._dock("Propiedades", self.pila_datos, "Propiedades")
        self.panel_resultado = self._dock("Resultado", self.pila_resultado, "Resultado")
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.panel_datos)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.panel_resultado)
        self.splitDockWidget(self.panel_datos, self.panel_resultado, Qt.Orientation.Vertical)
        self.resizeDocks([self.panel_datos], [330], Qt.Orientation.Horizontal)
        self.resizeDocks([self.panel_datos, self.panel_resultado], [560, 300], Qt.Orientation.Vertical)

        # páginas
        self._agregar("horno", PaginaTiempo("horno_olla", Lienzo, e if vista == "horno" else None, compacta=True))
        self._agregar("olla", PaginaTiempo("olla_distribuidor", Lienzo, e if vista == "olla" else None, compacta=True))

        # cinta, lectura y barra de estado
        arriba = QWidget()
        v = QVBoxLayout(arriba)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.cinta = Cinta(NOMBRE_APP, self.icono_app)
        self._armar_cinta()
        v.addWidget(self.cinta)
        v.addWidget(self._armar_lectura())
        self.setMenuWidget(arriba)
        self._armar_estado()
        self._estado_inicial = self.saveState()

        self.elegir(vista)
        self.setMinimumSize(1180, 680)
        self.resize(1480, 900)
        QTimer.singleShot(1500, precalentar)

    # -- construcción --------------------------------------------------------------------------------------------------------
    def _dock(self, titulo: str, contenido: QWidget, nombre: str) -> QDockWidget:
        d = QDockWidget(titulo.upper(), self)
        d.setObjectName(nombre)
        d.setWidget(contenido)
        d.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetMovable | QDockWidget.DockWidgetFeature.DockWidgetFloatable
                      | QDockWidget.DockWidgetFeature.DockWidgetClosable)
        return d

    def _armar_riel(self) -> QWidget:
        riel = QWidget()
        riel.setObjectName("Riel")
        v = QVBoxLayout(riel)
        v.setContentsMargins(0, 6, 0, 6)
        v.setSpacing(2)
        self._grupo_riel = QButtonGroup(self)
        self.botones_riel: dict[str, QToolButton] = {}
        from PySide6.QtCore import QSize

        for i, (clave, texto, nombre_icono, ayuda) in enumerate(VISTAS):
            b = QToolButton()
            b.setObjectName("RielBoton")
            b.setText(texto)
            b.setIcon(iconos.icono(nombre_icono))
            b.setIconSize(QSize(28, 28))
            b.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            b.setCheckable(True)
            b.setToolTip(f"<b>{NOMBRE_VISTA[clave]}</b>&nbsp;&nbsp;Ctrl+{i + 1}<br>{ayuda}")
            b.setStatusTip(ayuda)
            b.clicked.connect(lambda _=False, c=clave: self.elegir(c))
            self._grupo_riel.addButton(b, i)
            v.addWidget(b)
            self.botones_riel[clave] = b
            QShortcut(QKeySequence(f"Ctrl+{i + 1}"), self, activated=lambda c=clave: self.elegir(c))
        v.addStretch(1)
        return riel

    def _agregar(self, clave: str, pagina):
        """Reparte las tres partes de una página: datos al panel «Propiedades», gráficas al lienzo y resultado al panel
        «Resultado». Lo demás (botones de archivo, aviso al pie, tiempo grande) lo hacen aquí la cinta y la lectura."""
        self.paginas[clave] = pagina
        for w in (pagina.botones_archivo, pagina.pie, pagina.titular, pagina.rotulo_titular):
            w.hide()
        if hasattr(pagina, "obsoleto"):
            pagina.obsoleto.setText("Datos cambiados: se recalcula en un momento.")
        for columna in (pagina.columna_datos, pagina.columna_resultado):
            columna.setMinimumWidth(0)
            columna.setMaximumWidth(16777215)
        from PySide6.QtCore import QSize

        for lienzo in pagina.pestanas.findChildren(Lienzo):
            if getattr(lienzo, "barra", None) is not None:
                lienzo.barra.setIconSize(QSize(16, 16))
        pagina.pestanas.setTabPosition(pagina.pestanas.TabPosition.South)
        pagina.pestanas.setDocumentMode(True)
        for encabezado in pagina.columna_datos.findChildren(QLabel, "Encabezado"):
            marco = encabezado.parentWidget()
            cuerpos = [w for w in marco.findChildren(QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly)
                       if w is not encabezado]
            if cuerpos:
                _Plegable(encabezado, cuerpos[0])
        self._indices[clave] = self.lienzo.addWidget(pagina.pestanas)
        self.pila_datos.addWidget(pagina.columna_datos)
        self.pila_resultado.addWidget(pagina.columna_resultado)
        pagina.observadores.append(lambda _p, c=clave: self._actualizar_lectura() if c == self._clave else None)

    def _armar_cinta(self):
        c = self.cinta
        self.acciones = {}

        def A(clave, *args, **kw):
            self.acciones[clave] = accion(self, *args, **kw)
            return self.acciones[clave]

        inicio = c.pagina("Inicio")
        g = inicio.grupo("Cálculo")
        g.grande(A("calcular", "Calcular", "calcular", "Calcula ya el tiempo de vaciado con los datos de «Propiedades» (sin esperar "
                   "al recálculo automático).", lambda: self.actual().calcular(), "F5"))
        g.pequenos([A("restablecer", "Restablecer", "restablecer", "Vuelve a los valores con que abre el escenario.",
                      self._restablecer)])
        g = inicio.grupo("Escenario")
        g.grande(A("abrir", "Abrir", "abrir", "Abre un escenario guardado (JSON) o uno de los ejemplos.", lambda: self.actual().abrir(),
                   "Ctrl+O"))
        g.grande(A("guardar", "Guardar", "guardar", "Guarda los datos en pantalla como escenario (JSON).",
                   lambda: self.actual().guardar(), "Ctrl+S"))
        g = inicio.grupo("Exportar")
        g.pequenos([A("excel", "Excel", "excel", "Libro de Excel con el resumen, los datos con su estado y la serie, con gráficas.",
                      lambda: self.actual().exportar("xlsx"), "Ctrl+E"),
                    A("pdf", "PDF", "pdf", "Informe en PDF: resultado, datos con su estado y gráficas.",
                      lambda: self.actual().exportar("pdf"), "Ctrl+P"),
                    A("csv", "Serie (CSV)", "csv", "La serie en el tiempo, en CSV.", lambda: self.actual().exportar("csv"))])
        g.pequenos([A("copiar", "Copiar resumen", "copiar", "Copia el resultado en texto, para pegarlo en un correo o un informe.",
                      self.copiar_resumen, "Ctrl+Shift+C")])
        g = inicio.grupo("Vista")
        for clave, texto, nombre_icono, ayuda in VISTAS:
            g.grande(A(f"vista_{clave}", texto.replace("\n", " "), nombre_icono, ayuda, lambda c=clave: self.elegir(c), alternable=True))

        analisis = c.pagina("Análisis")
        g = analisis.grupo("Comparación")
        g.grande(A("comparar", "Añadir", "comparar", "Añade el resultado actual a la comparación de escenarios.",
                   self._anadir_a_comparacion, "Ctrl+D"))
        g.pequenos([A("vaciar", "Vaciar", "vaciar", "Quita todos los escenarios de la comparación.", self._vaciar_comparacion)])
        g = analisis.grupo("Estudios")
        g.grande(A("sensibilidad", "Sensibilidad", "sensibilidad", "Tiempo de vaciado al variar el diámetro del orificio y el "
                   "coeficiente de descarga.", self._sensibilidad))
        g.grande(A("mapas", "Mapas", "mapas", "Horno 3D: tiempo a ángulo fijo y a lo largo de la vida de la piquera.", self._mapas))
        g = analisis.grupo("Animación 3D")
        g.grande(A("reproducir", "Reproducir", "calcular", "Horno 3D y olla → distribuidor: reproduce o pausa la animación del "
                   "vaciado (Espacio en la pestaña «Vista 3D»).", self._reproducir))
        g.pequenos([A("al_inicio", "Al inicio", "restablecer", "Horno 3D y olla → distribuidor: lleva la animación al inicio.",
                      self._al_inicio)])

        vista = c.pagina("Vista")
        g = vista.grupo("Tema")
        g.grande(A("tema", "Oscuro / claro", "tema", "Cambia entre el tema oscuro y el claro.", self.alternar_tema, "Ctrl+Shift+T"))
        g = vista.grupo("Paneles")
        self.panel_datos.toggleViewAction().setIcon(iconos.icono("panel"))
        self.panel_resultado.toggleViewAction().setIcon(iconos.icono("panel"))
        g.pequenos([self.panel_datos.toggleViewAction(), self.panel_resultado.toggleViewAction()])
        g.grande(A("espacio", "Restablecer", "espacio", "Devuelve los paneles a su sitio y despliega la cinta.",
                   self.restablecer_espacio))
        g = vista.grupo("Cinta")
        g.grande(A("plegar", "Plegar", "cinta", "Pliega o despliega la cinta para dar más espacio a las gráficas.",
                   lambda: self.cinta.plegar(not self.cinta.plegada), "Ctrl+F1"))

        ayuda = c.pagina("Ayuda")
        g = ayuda.grupo("Ayuda")
        g.grande(A("ayuda", "Guía rápida", "ayuda", "Cómo se usa la ventana y sus atajos de teclado.", self.mostrar_ayuda, "F1"))
        g.grande(A("acerca", f"Acerca de {NOMBRE_APP}", "reloj", "Versión, alcance y advertencia de los resultados.", self.acerca))

        self.buscar = QLineEdit()
        self.buscar.setObjectName("Buscar")
        self.buscar.setPlaceholderText("Buscar un comando   Ctrl+K")
        self.buscar.setClearButtonEnabled(True)
        nombres = sorted({a.text().replace("\n", " ") for a in self.acciones.values()} | {"Propiedades", "Resultado"})
        completador = QCompleter(QStringListModel(nombres, self), self)
        completador.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completador.setFilterMode(Qt.MatchFlag.MatchContains)
        self.buscar.setCompleter(completador)
        completador.activated.connect(self.ejecutar_comando)
        self.buscar.returnPressed.connect(lambda: self.ejecutar_comando(self.buscar.text()))
        c.agregar_a_la_derecha(self.buscar)
        QShortcut(QKeySequence("Ctrl+K"), self, activated=lambda: (self.buscar.setFocus(), self.buscar.selectAll()))

    def _armar_lectura(self) -> QWidget:
        barra = QWidget()
        barra.setObjectName("Lectura")
        h = QHBoxLayout(barra)
        h.setContentsMargins(12, 4, 12, 4)
        h.setSpacing(22)
        self.lectura_vista = QLabel()
        self.lectura_vista.setObjectName("LecturaVista")
        h.addWidget(self.lectura_vista)
        self.lecturas = []
        for i in range(4):
            caja = QVBoxLayout()
            caja.setSpacing(0)
            rotulo, valor = QLabel(), QLabel("—")
            rotulo.setObjectName("LecturaRotulo")
            valor.setObjectName("LecturaPrincipal" if i == 0 else "LecturaValor")
            caja.addWidget(rotulo)
            caja.addWidget(valor)
            h.addLayout(caja)
            self.lecturas.append((rotulo, valor))
        h.addStretch(1)
        insignia = QLabel("PRELIMINAR")
        insignia.setObjectName("Insignia")
        insignia.setToolTip(AVISO)
        h.addWidget(insignia)
        return barra

    def _armar_estado(self):
        e = self.statusBar()
        e.showMessage("Listo. Arrastre el rótulo de un dato para cambiar su valor; Ctrl+K busca un comando; F1 abre la guía.")
        b = QToolButton()
        b.setText(f"Tema: {temas.NOMBRES[self.nombre_tema]}")
        b.setToolTip("Cambiar entre el tema oscuro y el claro (Ctrl+Shift+T)")
        b.clicked.connect(self.alternar_tema)
        e.addPermanentWidget(b)
        self.boton_tema = b
        version = QLabel(f"{NOMBRE_APP} {VERSION_MODELO}")
        e.addPermanentWidget(version)

    # -- vistas ---------------------------------------------------------------------------------------------------------------
    def actual(self):
        return self.paginas[self._clave]

    def elegir(self, clave: str):
        if clave == "horno3d" and clave not in self.paginas:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            try:
                self._agregar("horno3d", PaginaHorno(self._ruta_3d))
            finally:
                QApplication.restoreOverrideCursor()
        self._clave = clave
        i = self._indices[clave]
        for pila in (self.lienzo, self.pila_datos, self.pila_resultado):
            pila.setCurrentIndex(i)
        self.botones_riel[clave].setChecked(True)
        for c, *_ in VISTAS:
            self.acciones[f"vista_{c}"].setChecked(c == clave)
        directo = isinstance(self.actual(), PaginaTiempo)
        self.acciones["sensibilidad"].setEnabled(directo)
        self.acciones["restablecer"].setEnabled(directo)
        self.acciones["mapas"].setEnabled(not directo)
        con_3d = getattr(self.actual(), "vista3d", None) is not None
        for clave in ("reproducir", "al_inicio"):
            self.acciones[clave].setEnabled(con_3d)
        self._actualizar_lectura()

    def _actualizar_lectura(self):
        if self._clave is None:
            return
        self.lectura_vista.setText(NOMBRE_VISTA[self._clave])
        filas, estado = indicadores_de(self.actual())
        for i, ((rotulo, valor), (texto, cifra)) in enumerate(zip(self.lecturas, filas)):
            rotulo.setText(texto)
            valor.setText(cifra)
            if i == 0:
                nombre = "LecturaObsoleta" if estado != "ok" else "LecturaPrincipal"
                if valor.objectName() != nombre:
                    valor.setObjectName(nombre)
                    valor.style().unpolish(valor)
                    valor.style().polish(valor)
                valor.setToolTip({"obsoleto": "Los datos cambiaron: F5 para recalcular.",
                                  "error": "No se pudo calcular: ver el panel «Resultado»."}.get(estado, ""))

    def _ir_a_pestana(self, texto: str):
        p = self.actual().pestanas
        for i in range(p.count()):
            if p.tabText(i) == texto:
                p.setCurrentIndex(i)

    # -- comandos -------------------------------------------------------------------------------------------------------------
    def _restablecer(self):
        if isinstance(self.actual(), PaginaTiempo):
            self.actual().restablecer()

    def _anadir_a_comparacion(self):
        self.actual().anadir_a_comparacion()
        self._ir_a_pestana("Comparar")

    def _vaciar_comparacion(self):
        self.actual().vaciar_comparacion()

    def _sensibilidad(self):
        if isinstance(self.actual(), PaginaTiempo):
            self._ir_a_pestana("Sensibilidad")
            self.actual().calcular_sensibilidad()

    def _mapas(self):
        if isinstance(self.actual(), PaginaHorno):
            self._ir_a_pestana("Mapas")
            self.actual().calcular_mapas()

    def _reproducir(self):
        if getattr(self.actual(), "vista3d", None) is not None:
            self._ir_a_pestana("Vista 3D")
            self.actual().vista3d.alternar()

    def _al_inicio(self):
        if getattr(self.actual(), "vista3d", None) is not None:
            self._ir_a_pestana("Vista 3D")
            self.actual().vista3d.ir_a(0.0)

    def ejecutar_comando(self, texto: str) -> bool:
        t = texto.strip().lower()
        for a in list(self.acciones.values()) + [self.panel_datos.toggleViewAction(), self.panel_resultado.toggleViewAction()]:
            if a.text().replace("\n", " ").lower() == t and a.isEnabled():
                self.buscar.clear()
                a.trigger()
                return True
        self.statusBar().showMessage(f"No hay un comando «{texto}».", 4000)
        return False

    def resumen_texto(self) -> str:
        p = self.actual()
        if p.resultado is None:
            return ""
        if isinstance(p, PaginaHorno):
            from ..reporte import resumen

            return resumen(p.resultado)
        from ..reporte_tiempo import texto

        return texto(p.escenario_corrido, p.resultado)

    def copiar_resumen(self):
        texto = self.resumen_texto()
        if texto:
            QApplication.clipboard().setText(f"{NOMBRE_APP} {VERSION_MODELO}. {AVISO}\n{texto}")
            self.statusBar().showMessage("Resumen copiado al portapapeles.", 4000)

    def restablecer_espacio(self):
        self.restoreState(self._estado_inicial)
        self.panel_datos.show()
        self.panel_resultado.show()
        self.cinta.plegar(False)

    def alternar_tema(self):
        cambiar_tema(self, "claro" if self.nombre_tema == "oscuro" else "oscuro")

    def mostrar_ayuda(self):
        QMessageBox.information(self, f"{NOMBRE_APP}: guía rápida", GUIA)

    def acerca(self):
        QMessageBox.about(self, NOMBRE_APP, f"<b>{NOMBRE_APP} {VERSION_MODELO}</b><br>Tiempo de vaciado del horno (EAF) a la olla y "
                          f"de la olla al distribuidor con las ecuaciones de flujo (balance de masa, Bernoulli y Torricelli)."
                          f"<br><br>{AVISO}")

    # -- sesión --------------------------------------------------------------------------------------------------------------
    def recordar(self, ajustes: QSettings):
        ajustes.setValue("geometria", self.saveGeometry())
        ajustes.setValue("estado", self.saveState())
        ajustes.setValue("vista", self._clave)
        ajustes.setValue("cinta_plegada", self.cinta.plegada)
        ajustes.setValue("tema", self.nombre_tema)

    def restaurar(self, ajustes: QSettings, vista: bool = True):
        if ajustes.value("geometria") is not None:
            self.restoreGeometry(ajustes.value("geometria"))
        if ajustes.value("estado") is not None:
            self.restoreState(ajustes.value("estado"))
        self.cinta.plegar(str(ajustes.value("cinta_plegada", "false")).lower() == "true")
        if vista and ajustes.value("vista") in ("horno", "olla", "horno3d"):
            self.elegir(ajustes.value("vista"))


GUIA = """<b>Cómo se usa</b><br>
1. Elija la vista en el riel de la izquierda: horno → olla, horno con su cavidad 3D, u olla → distribuidor.<br>
2. Cambie los datos en el panel «Propiedades». El resultado se actualiza solo (en la vista 3D, casi un segundo después).<br>
3. Lea el resultado en la línea de cifras de arriba y el detalle en el panel «Resultado».<br><br>
<b>Datos</b><br>
Arrastre el rótulo de un dato a izquierda o derecha para cambiar su valor (con Mayúsculas, de diez en diez; con Ctrl, de décima
en décima). La marca de color junto al rótulo es el estado del dato; la ayuda emergente dice de dónde sale. Un clic en el título
de una sección la pliega.<br><br>
<b>Atajos</b><br>
F5 calcular · Ctrl+1/2/3 vistas · Ctrl+O abrir · Ctrl+S guardar · Ctrl+E Excel · Ctrl+P PDF · Ctrl+Shift+C copiar el resumen ·
Ctrl+D añadir a la comparación · Ctrl+K buscar un comando · Ctrl+F1 plegar la cinta · Ctrl+Shift+T tema · F1 esta guía."""


_VENTANAS: list = []


def preparar(qapp, nombre_tema: str) -> str:
    temas.aplicar(nombre_tema)
    return tema_qt.aplicar(qapp, 9.5) + temas.hoja()


def cambiar_tema(ventana: VentanaEstudio, nombre: str) -> VentanaEstudio:
    """Cierra la ventana y abre otra con el tema elegido, con los mismos escenarios, la misma vista y los paneles igual."""
    guardados = {}
    for clave in ("horno", "olla"):
        try:
            guardados[clave] = ventana.paginas[clave].escenario()
        except ValueError:
            guardados[clave] = None
    estado, geometria, vista, plegada = ventana.saveState(), ventana.saveGeometry(), ventana._clave, ventana.cinta.plegada
    hoja = preparar(aplicacion_qt(), nombre)
    nueva = VentanaEstudio(nombre_tema=nombre)
    for clave, e in guardados.items():
        if e:
            nueva.paginas[clave].poner_escenario(es.completar(e))
            nueva.paginas[clave].calcular()
    nueva.setStyleSheet(hoja)
    nueva.restoreGeometry(geometria)
    nueva.restoreState(estado)
    nueva.cinta.plegar(plegada)
    nueva.elegir(vista)
    nueva.show()
    _VENTANAS.append(nueva)
    ventana.close()
    return nueva


def probar_ventana(nombre_tema: str = "oscuro") -> int:
    """Abre la ventana, recorre vistas y pestañas, exporta y cierra. 0 si todo funcionó."""
    import tempfile
    import time

    try:
        qapp = aplicacion_qt()
        hoja = preparar(qapp, nombre_tema)
        inicio = time.perf_counter()
        v = VentanaEstudio(nombre_tema=nombre_tema)
        v.setStyleSheet(hoja)
        v.show()
        qapp.processEvents()
        apertura = time.perf_counter() - inicio
        for clave in ("horno", "horno3d", "olla"):
            v.elegir(clave)
            p = v.actual()
            for i in range(p.pestanas.count()):
                p.pestanas.setCurrentIndex(i)
                qapp.processEvents()
            v._anadir_a_comparacion()
            with tempfile.TemporaryDirectory() as carpeta:
                for ext in ("xlsx", "pdf", "csv"):
                    p.exportar_en(Path(carpeta) / f"{clave}.{ext}")
        tiempos = tuple(v.paginas[c].resultado.tiempo for c in ("horno", "horno3d", "olla"))
        icono = v.icono_cargado
        v.close()
        qapp.processEvents()
    except Exception as error:  # noqa: BLE001
        print(f"  NO: la ventana falló: {type(error).__name__}: {error}")
        return 1
    if not icono:
        print("  NO: el icono no se pudo dibujar")
        return 1
    print(f"  ok  ventana ({nombre_tema}) abierta en {apertura:.1f} s, calculada (horno {tiempos[0]:.0f} s; horno 3D "
          f"{tiempos[1]:.0f} s; olla {tiempos[2] / 60:.0f} min), exportada y cerrada")
    return 0


def main(ruta_escenario: str | None = None, nombre_tema: str | None = None) -> int:
    qapp = aplicacion_qt()
    ajustes = QSettings(*AJUSTES)
    nombre_tema = nombre_tema or str(ajustes.value("tema", "oscuro"))
    if nombre_tema not in temas.TEMAS:
        nombre_tema = "oscuro"
    hoja = preparar(qapp, nombre_tema)
    try:
        v = VentanaEstudio(ruta_escenario, nombre_tema)
    except ValueError as error:
        QMessageBox.warning(None, NOMBRE_APP, str(error))
        v = VentanaEstudio(nombre_tema=nombre_tema)
    v.restaurar(ajustes, vista=not ruta_escenario)
    v.setStyleSheet(hoja)
    v.show()
    _VENTANAS.append(v)
    qapp.aboutToQuit.connect(lambda: _VENTANAS[-1].recordar(ajustes))
    return qapp.exec()


__all__ = ["VentanaEstudio", "main", "probar_ventana", "cambiar_tema", "preparar", "tema"]
