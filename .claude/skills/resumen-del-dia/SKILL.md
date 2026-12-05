---
name: resumen-del-dia
description: Panorama de los cinco proyectos en una sola vista (sólo lectura): ramas abiertas y PR pendientes, estado de la CI, decisiones abiertas del usuario y qué sigue según cada docs/siguiente-sesion.md. Úsala al empezar el día o una sesión.
argument-hint: "[repositorio | todos]"
---

# Resumen del día

Sólo lectura. No modifica nada. Repositorios y archivos de estado: `.claude/skills/_comun/repos.md`. La integración de GitHub por MCP no está disponible: se usa `gh api` (REST).

Para cada repositorio (por omisión, los cinco):

1. `git fetch --all --prune`; `bash .claude/skills/revisar-ramas/analizar.sh /home/user/<repo>` para ramas y PR.
2. **PR abiertos**: `gh api -X GET repos/moro079-boop/<repo>/pulls -f state=open`: número, título, rama, borrador o no, antigüedad. Señalar PR que se solapan (por ejemplo dos sesiones creando la misma versión) y los que tienen CI fallida (`gh api repos/…/commits/<sha>/check-runs`).
3. **Último avance**: primera entrada de la bitácora (identificador, fecha, título) y fecha de la última verificación.
4. **Qué sigue**: sección «Lo siguiente» de `docs/siguiente-sesion.md` (SGW: pendientes de `CLAUDE.md`).
5. **Decisiones abiertas del usuario**: lo que `docs/pendientes.md` (o `CLAUDE.md` en SGW) deja pendiente de decisión, tal cual, sin cerrarlo.

**Salida:** una tabla de una fila por repositorio (ramas, PR abiertos, CI, último avance) y debajo «Para atender hoy», máximo siete puntos ordenados por urgencia: PR por revisar, ramas para `revisar-ramas`, decisiones que esperan al usuario, divergencias entre repositorios (por ejemplo estilo desincronizado, `sincronizar-estilo`). Cifras y fechas sólo las que se leyeron; lo que no se pudo leer se dice.
