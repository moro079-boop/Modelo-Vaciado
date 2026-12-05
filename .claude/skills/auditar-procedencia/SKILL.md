---
name: auditar-procedencia
description: Revisa de forma independiente (sólo lectura) los cambios de una rama contra main para detectar datos sin procedencia o estado, tasas sin medición no marcadas como preliminares, carpetas de sólo lectura modificadas, decisiones del usuario cerradas sin registro, versiones cambiadas sin pedido y archivos que no deben subirse. Úsala antes de un PR.
argument-hint: "[repositorio]"
---

# Auditar procedencia

Sólo lectura: no se corrige nada, se informa. Mapa de reglas por repositorio: `.claude/skills/_comun/repos.md` y el `AGENTS.md`/`CLAUDE.md` del repositorio.

1. **Alcance.** `git diff origin/main...HEAD` (y el árbol de trabajo sin commit) del repositorio indicado.
2. **Datos.** En archivos de datos (`datos/`, JSON de plantas, catálogos, `coeficientes.xlsx`, libros y CSV) y en constantes del código: cada cota, tasa, coeficiente, fecha o validación nueva tiene procedencia y estado (cota del plano, medido a escala, supuesto, heredado sin verificar, ejemplo, dato del usuario). Marcar lo que no lo tiene. Una tasa de desgaste o un parámetro hidráulico sin medición de planta debe figurar como **preliminar** en el archivo, en la interfaz y en los reportes.
3. **Sólo lectura.** Cambios en `referencia/lwd_v1_1/`, `modelo_vaciado/horno3d/` (salvo importaciones), `terceros/`, versiones archivadas de Fenix, `proyectos/Archivo/`, `04 - Código/`, `originales/`, `datos/fuentes/`. Cualquier modificación se informa como **crítica**.
4. **Decisiones.** Entradas de `pendientes.md` o de `CLAUDE.md` pasadas a «cerrada» o con un valor fijado sin que conste la decisión del usuario y su fecha. Valores provisionales no declarados como tales.
5. **Versiones y alcance.** Cambio de versión, de visibilidad o de numeración que nadie pidió; cambios fuera del alcance del pedido.
6. **Reglas del proyecto.** LWD: `float32` y unidades internas, formatos Excel/JSON. SGW: el desgaste medido sólo se define en `vd_medicion.py`; los coeficientes sólo en el catálogo; el veredicto no esconde su validez. LWD-EAF y Modelo-Vaciado: signos y coordenadas del horno. Fenix: cálculo sin cambios si se declaró así.
7. **Higiene.** Cachés, credenciales, entornos, reportes generados o binarios (`dist/`, `*.exe`, `__pycache__`) en el diff. Pruebas modificadas para pasar.
8. **Salida:** lista por gravedad (crítico, atención, nota) con archivo y línea, y qué falta para resolverla. Sin hallazgos: decirlo y qué se revisó.
