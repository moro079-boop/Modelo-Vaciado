---
name: empaquetar-ejecutable
description: Obtiene el ejecutable (ZIP) de un proyecto elegido en el mismo mensaje (LWD-EAF, Modelo-Vaciado/TapFlow, Ladle-Wear-Diagnosis-, Slide-Gate-Wear-Model, Fenix, Scrap de Modelo-Chatarra-NTE, SEN de Modelo-Desgaste-SEN) y lo entrega en el chat. Para Windows usa el flujo de GitHub Actions del repositorio; sólo construye en Linux si el usuario lo acepta. Úsala cuando se necesite el .exe.
disable-model-invocation: true
argument-hint: "<proyecto> [interfaz: qt|tk|site|carpeta|archivo]"
---

# Empaquetar el ejecutable

Mapa de proyectos, flujos y artefactos: `.claude/skills/_comun/repos.md`.

## Antes de empezar

1. **Proyecto e interfaz** vienen en el mensaje del usuario. Si falta alguno, preguntar con `AskUserQuestion`. SGW: `qt`, `tk` o `site`; LWD: `carpeta` o `archivo`; Fenix: Tk o Qt.
2. **Limitación a declarar siempre:** esta sesión es Linux. PyInstaller no genera `.exe` de Windows desde Linux; un ZIP hecho aquí es un ejecutable de Linux y **no sirve en planta**.
3. **Regla de Defender** (`docs/ejecutable-bloqueado-por-defender.md`): un `.exe` recién construido puede no abrir en el equipo de planta (se midió que uno de 1 día no abre y los de 6 días o más sí). Se avisa al entregar: construir con antelación, no reconstruir sin necesidad.
4. Todo lo que se construye va a `dist/`, que **no** se versiona ni se sube.

## Ruta A: Windows desde la CI (la que sirve para planta)

Aplica a LWD-EAF, Modelo-Vaciado, Ladle-Wear-Diagnosis-, SGW y Modelo-1D-TT (Fenix).

1. La rama con el código que se quiere empaquetar debe estar **empujada**. Comprobar el flujo: `gh api repos/moro079-boop/<repo>/actions/workflows`.
2. Buscar una ejecución existente de ese commit: `gh api -X GET repos/moro079-boop/<repo>/actions/runs -f head_sha=<sha>`. Si ya hay una terminada con artefacto, usarla (evita reconstruir).
3. Si no hay: lanzarla (`push` ya dispara LWD-EAF y Modelo-Vaciado; en LWD y SGW, `workflow_dispatch`):

   ```bash
   gh api -X POST repos/moro079-boop/<repo>/actions/workflows/<archivo.yml>/dispatches -f ref=<rama>
   ```

   Fenix (Modelo-1D-TT), versión que pida el usuario: `gh api -X POST repos/moro079-boop/Modelo-1D-TT/actions/workflows/ejecutable-windows.yml/dispatches -f ref=<rama> -f 'inputs[carpeta]=proyectos/Fenix/Fenix v1.1' -f 'inputs[interfaz]=qt'`; la carpeta es la de la versión pedida (comprobar que existe) y el artefacto lleva la versión en el nombre.

   (LWD admite entradas `pruebas` y `comprobar`: preguntar si se omiten para ahorrar tiempo.) No esperar con `sleep` ni sondeos: programar un aviso con `send_later` (unos 10 minutos) y terminar el turno.
4. Con la ejecución terminada en verde: listar artefactos (`gh api repos/…/actions/runs/<id>/artifacts`), descargar el ZIP:

   ```bash
   gh api repos/moro079-boop/<repo>/actions/artifacts/<id>/zip > /tmp/claude-0/s/120567187762/scratchpad/<nombre>.zip
   ```

   y comprobar que abre (`unzip -l`) y su tamaño.
5. **Entregar el ZIP en el chat** con `SendUserFile` (`display: attach`). Dar versión, commit, tamaño y SHA-256 (`sha256sum`).
6. Si la ejecución falla o la descarga la bloquea el proxy, informar el motivo exacto (paso del flujo, host) y no insistir; proponer ejecutarlo desde la pestaña Actions del repositorio.

## Ruta C: Modelo-Chatarra-NTE y Modelo-Desgaste-SEN (sin flujo de Windows)

Ninguno de los dos tiene flujo de Windows en GitHub. Scrap se construye con `scrap/construir_exe_windows.bat` (o `construir_exe_windows_3d.bat`) y SEN con `pyinstaller sen_app.spec`, ambos en Windows; los ejecutables de Scrap se publican como Release de GitHub y no se versionan. Desde esta sesión sólo se puede hacer la Ruta B (Linux, no sirve en planta) o proponer al usuario crear un flujo de GitHub Actions como el de los demás repositorios; crearlo es decisión suya.

## Ruta B: construir en esta sesión (Linux)

Sólo si el usuario lo acepta sabiendo que no es de Windows. Entrar en la carpeta indicada, instalar dependencias, `python empaquetado/construir.py [...]`, ejecutar la autocomprobación (`--comprobar`/`--probar-ventana`), comprimir `dist/…` y entregarlo con `SendUserFile`, etiquetado «Linux».

## Cierre

Informar qué se entregó (proyecto, interfaz, plataforma, versión, commit), lo que no se pudo verificar (apertura en Windows, Defender) y que la prueba real en un escritorio de Windows sigue pendiente.
