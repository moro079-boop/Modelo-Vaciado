---
name: sincronizar-estilo
description: Compara docs/estilo-de-documentos.md de los siete repositorios (LWD-EAF, Modelo-1D-TT, Ladle-Wear-Diagnosis-, Modelo-Vaciado, Slide-Gate-Wear-Model, Modelo-Chatarra-NTE, Modelo-Desgaste-SEN) y la carpeta .claude/skills/, muestra las diferencias y propaga la versión elegida a todos con un PR por repositorio. Úsala cuando cambie el estilo o un skill.
disable-model-invocation: true
argument-hint: "[estilo | skills | ambos]"
---

# Sincronizar estilo y skills

El estilo de documentos «si cambia, se cambia en todos» y los skills viven copiados, idénticos, en `.claude/skills/` de cada repositorio. Esta skill los mantiene iguales. Mapa: `.claude/skills/_comun/repos.md`.

## Procedimiento

1. **Comparar.** Incluir también `docs/plantillas/` (plantilla de Word) y `.claude/skills/armar-presentacion/`. Para el estilo: `md5sum` de `docs/estilo-de-documentos.md` en cada repositorio y `diff` contra el de la sesión. Para los skills: `diff -r .claude/skills` entre repositorios (ignorar `__pycache__`).
2. **Elegir la referencia.** Normalmente el archivo del repositorio donde se acaba de editar. Si hay diferencias en dos o más repositorios que no se explican por la edición reciente, mostrar un resumen (qué línea difiere y dónde) y **preguntar cuál manda**. Diferencias conocidas a resolver: «cuatro», «cinco» o «siete» proyectos en el encabezado del estilo (Modelo-Vaciado ya lista cinco) y listas de proyectos en `AGENTS.md`/`CLAUDE.md`.
3. **Propagar** a cada repositorio que difiere, en su rama de sesión (si el repositorio no está en `/home/user`, adjuntarlo con `add_repo`). Copiar sólo lo elegido; no tocar nada más.
4. **Entrega por repositorio:** commit con mensaje claro y pie de atribución, push a la rama de la sesión, PR en borrador (sólo si no hay uno abierto con ese fin). Entrada en la bitácora de cada repositorio (una línea: «sincronización de estilo/skills», motivo y origen) según su formato.
5. Informar: qué cambió en cada repositorio, qué quedó igual y los enlaces de los PR.

Nunca se modifican repositorios fuera de los siete ni ramas que no sean la de la sesión.
