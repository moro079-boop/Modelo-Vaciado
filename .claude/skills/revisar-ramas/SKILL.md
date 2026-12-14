---
name: revisar-ramas
description: Revisa las ramas remotas de uno o de los siete repositorios (LWD-EAF, Modelo-1D-TT, Ladle-Wear-Diagnosis-, Modelo-Vaciado, Slide-Gate-Wear-Model, Modelo-Chatarra-NTE, Modelo-Desgaste-SEN) y propone cuáles fusionar, archivar (renombrar a archivo/…) o borrar. Renombra con confirmación; nunca borra ni fusiona. Úsala para limpiar ramas de sesión acumuladas.
disable-model-invocation: true
argument-hint: "[repositorio ... | todos]"
---

# Revisar ramas

Argumento: uno o varios repositorios, o `todos` (por omisión, `todos`). Mapa de repositorios: `.claude/skills/_comun/repos.md`.

## Límites (decisión del usuario, 2026-12-05)

- **Puede:** proponer y **renombrar** a `archivo/<tema>`.
- **No puede:** borrar ramas ni fusionar. Las ramas a borrar se listan con el comando para que lo ejecute el usuario; las de fusionar se proponen como pull request.
- Nunca se toca `main`, la rama de esta sesión ni una rama con commits de las últimas 48 h (puede ser otra sesión activa).

## Procedimiento

1. Para cada repositorio, ejecutar `bash .claude/skills/revisar-ramas/analizar.sh /home/user/<repo>` (sólo lectura). Da por rama: adelante/atrás de `main`, fecha y asunto del último commit, estado del PR y si ya está contenida en `main`.
2. Clasificar cada rama:
   - **Fusionada** (PR fusionado o contenida en `main`): candidata a **borrar** (lo hace el usuario).
   - **Con trabajo propio sin fusionar y sin PR o con PR abierto**: candidata a **fusionar** (se indica qué contiene, leyendo el asunto de sus commits y el diff resumido) o, si es historia que no se desarrolla, a **archivar**.
   - **Sin cambios propios** (0 adelante): candidata a borrar.
   - **Reciente** (menos de 48 h) o **de la sesión actual**: «no tocar».
   - Ramas `archivo/…`, `herramienta/…` y las que el `CLAUDE.md` del repositorio declara permanentes (Modelo-1D-TT: `archivo/ventana-original`, `archivo/ventana-brasa`, `herramienta/mente-de-sesiones`): se dejan.
3. Presentar **una sola tabla** por repositorio: rama, qué guarda (una línea), adelante/atrás, último commit, acción propuesta y motivo. Debajo, los comandos de borrado para el usuario, en bloques `bash` separados.
4. Esperar la confirmación. Con las ramas que el usuario confirme archivar, renombrar con la API (conserva los PR):

   ```bash
   gh api -X POST repos/moro079-boop/<repo>/branches/<rama-codificada>/rename -f new_name=archivo/<tema>
   ```

   Si la API lo rechaza, informarlo y dar el comando alternativo; no improvisar con borrar y volver a crear.
5. Terminar con lo hecho y lo pendiente. Si una rama archivada cambia lo que dice un `CLAUDE.md` o `AGENTS.md` (listas de ramas), señalarlo; la edición va con `cerrar-sesion`.
