# Documento completo

`documento-completo.pdf` reúne en un solo PDF todo el proyecto Escanea y Entra al 14 de
diciembre de 2026: la investigación, la gestión, el sistema construido y la base de datos.
Tiene 191 páginas en cinco partes:

| Parte | Capítulos | De dónde sale |
|---|---|---|
| Presentación | Qué es el proyecto, cómo está organizado el documento, fuentes | `capitulos/presentacion.tex` |
| I. Investigación | Protocolo completo en el orden de la lista de cotejo; informe de avances (13 oct) | `../secciones/`, cargadas tal cual |
| II. Gestión del proyecto | Avance de Gestión de Proyectos (Niza); plan integral v1.4; PERT, ruta crítica y COCOMO | `../Niza/gestion/` tal cual; `partes/plan-integral.tex` y `partes/pert-ruta-critica.tex` |
| III. Sistema | Documentación técnica con capturas y migración poscuántica; decisiones de arquitectura | `partes/sistema.tex`, `partes/decisiones.tex` |
| IV. Base de datos | Cómo se desarrolló; propuesta de 61 tablas completa; modelo implementado de 15 tablas | `capitulos/bd-desarrollo.tex`, `partes/bd-propuesta.tex`, `partes/bd-implementada.tex` |
| V. Anexos | Apéndices A a G del protocolo; glosario del sistema; reglas del TESCHA | `../apendices/` tal cual; `partes/glosario.tex`, `partes/reglas-tescha.tex` |

Las referencias de todo el documento van juntas al final (`../citas.bib` y
`../documentacion-integral/fuentes.bib`).

## Cómo se compila

Dentro de esta carpeta:

```sh
python3 generar.py                         # vuelve a generar partes/
latexmk -lualatex documento-completo.tex
```

Se compila con LuaLaTeX y TeX Gyre Heros; no necesita Arial.

`generar.py` produce lo que no puede cargarse con `\input` tal cual:

- El cuerpo del plan integral, del PERT y de la documentación del sistema, sin su portada ni su
  índice. A sus etiquetas les pone un prefijo (`pi-`, `pert-`, `sis-`) para que no choquen.
- La propuesta de base de datos, convertida de Markdown a LaTeX desde
  `fuentes/base-datos-propuesta.md`, copia del documento de Google «Base de datos del sistema de
  asistencia QR» (20 de noviembre de 2026).
- El modelo implementado, leído de `servidor/app/modelos.py` del repositorio `escanea-y-entra`
  (se guarda también en `fuentes/modelo-implementado.json`), y las decisiones de arquitectura,
  el glosario y las reglas del TESCHA de su carpeta `docs/`.

Por omisión busca el sistema en `../../escanea-y-entra`; otra ruta va con
`--sistema RUTA`. Si no lo encuentra, conserva las partes del sistema ya generadas.

## Qué actualizar

- Si cambia un texto de la investigación, de los apéndices o de Niza, basta con recompilar.
- Si cambia el plan integral, el PERT, la documentación del sistema o el código del sistema,
  hay que correr `generar.py` antes de compilar.
- Si cambia el documento de Google de la base de datos, hay que reemplazar
  `fuentes/base-datos-propuesta.md` con la nueva exportación en Markdown.
- `capitulos/bd-desarrollo.tex` (historia de las migraciones y relación entre los dos modelos)
  se escribe a mano: hay que revisarlo cuando se agregue una migración.
