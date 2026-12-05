"""Ejemplo mínimo: genera `ejemplo.docx` con todos los bloques de la plantilla."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from plantilla_word import Documento

doc = Documento(fecha="Diciembre 2026", area="T&P Refractarios")
doc.portada("Título del documento: subtítulo técnico", "Versión v1.0",
            datos=[("Proyecto", "Nombre del proyecto (programa **X**)"), ("Versión", "X v1.0"),
                   ("Registró", "Nombre y apellidos")],
            resumen=["Primer párrafo del resumen, con **términos clave** en negrita.",
                     "Segundo párrafo: temperatura T_{amb} = 25 °C y 10^{-3} de tolerancia."])
doc.contenido()
doc.seccion("Objetivo y alcance")
doc.subseccion("Objetivo general")
doc.parrafo("Texto de cuerpo en Georgia 11. Se pueden usar **negritas**, *cursivas* y subíndices como T_{amb}.")
doc.lista(["Primera viñeta con **énfasis**.", "Segunda viñeta."])
doc.lista(["Primer paso.", "Segundo paso."], ordenada=True)
doc.tabla(["Etapa", "Pregunta que responde", "Estado"],
          [["1 · Perfil térmico", "¿Cuál es el perfil de temperatura?", "**Cerrada.** Interfaz completa."],
           ["2 · Enfriamiento", "¿Cómo se enfría la olla vacía?", "En progreso."]],
          anchos=[2300, 4300, 3322], titulo="Las etapas del proyecto")
doc.subseccion("Segundo apartado")
doc.nota("Nota breve en tamaño pequeño.")
doc.referencias(["Autor, A. (2020). *Título del libro*. Editorial."])
doc.guardar(Path(__file__).with_name("ejemplo.docx"))
print("ejemplo.docx generado")
