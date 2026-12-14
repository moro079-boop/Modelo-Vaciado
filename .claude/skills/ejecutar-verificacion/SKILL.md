---
name: ejecutar-verificacion
description: Corre la batería de pruebas de uno o varios repositorios (el usuario elige cuáles en el mismo mensaje o se le pregunta), resume pasa/falla, compara con la última verificación registrada y señala regresiones y pruebas modificadas. Úsala antes de cada commit o PR.
argument-hint: "[repositorio ... | todos]"
---

# Ejecutar verificación

1. **Elegir repositorios.** Los que diga el usuario en su mensaje (`LWD-EAF`, `Modelo-1D-TT`, `LWD`, `Modelo-Vaciado`, `SGW`, `Modelo-Chatarra-NTE` (`NTE`), `Modelo-Desgaste-SEN` (`SEN`), o `todos`). Si no los dijo, preguntar con `AskUserQuestion` (selección múltiple, uno por repositorio) antes de ejecutar nada. Modelo-1D-TT: confirmar también la versión de Fenix (por omisión, la en curso).
2. **Preparar el entorno** del repositorio si falta algo (`pip install -r requirements*.txt`; sin red ajena a los índices permitidos, declararlo). Las pruebas de ventana usan `xvfb-run -a`. Leer los pasos de `.github/workflows/` y de `CLAUDE.md` para copiar los comandos reales: el mapa `_comun/repos.md` es un resumen, no la fuente.
3. **Ejecutar** la batería de cada repositorio (en segundo plano las largas, con `-n auto` si el repositorio lo usa). No usar `--trace` de Playwright. Registrar comando, versión de Python y bibliotecas clave.
4. **Resumen** por repositorio: pasadas, falladas, omitidas (con el motivo de las omisiones, p. ej. sin tkinter) y tiempo. Las fallas con su salida mínima.
5. **Comparar** con la última verificación registrada (`docs/siguiente-sesion.md`, `estado-verificacion.md` o la bitácora): cifras distintas, pruebas que ya no existen, pruebas nuevas.
6. **Alertar** si en el diff aparece una prueba o un valor esperado modificado: no se cambia una prueba para ocultar una divergencia; se informa y se pregunta.
7. No escribir en la bitácora ni en los documentos: eso lo hace `cerrar-sesion` con estos resultados.
