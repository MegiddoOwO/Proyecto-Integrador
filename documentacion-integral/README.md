# Plan integral de Escanea y Entra

Documento independiente de las entregas anteriores. Versión 1.4: atiende las correcciones anotadas en `../output/pdf/plan-integral-escanea-y-entra11.pdf`. Portada con los logos actuales (28 Aniversario TESCHA e ISC), título «Escanea y Entra» y carrera arriba; sin sangría después de títulos, tablas, notas y listas; listas alineadas al margen; texto justificado en tablas; sin subtítulos (ninguno llegaba a tres párrafos), con tablas y figuras numeradas, citadas en el texto y con nota de fuente (elaboración propia). La tabla de resultados del 13 de noviembre se titula «Comparación de tiempos». Corte: 13 de noviembre de 2026.

- PDF para lectura: [plan-integral-escanea-y-entra.pdf](../output/pdf/plan-integral-escanea-y-entra.pdf).
- Fuente editable: `plan-integral.tex`, `fuentes.bib` y la base compartida `../citas.bib`.
- PERT original: [pestaña PERT Escanea y Entra, gid=1001](https://docs.google.com/spreadsheets/d/1OPwoyW0Szve5_up1tRR9yeShl-_CUFiBBaYvUr-OOFY/edit?gid=1001).
- Copia de valores consultados: `pert-hoja-fuente.json` (A1:J41). La hoja no se modificó.
- Cálculos: `calcular_pert.py` y `pert-resultados.json`. Las tablas `pert-estimaciones.tex`, `pert-calculos.tex` y `gantt.tex` se regeneran.
- Procedencia de archivos locales: `procedencia.json`, con hashes de los archivos técnicos principales consultados; no incluye vectores ni imágenes biométricas.

## Contenido

Alcance y objetivos, inventario de evidencias y código facial, arquitectura QR y facial, dependencias técnicas y de trabajo, resultados históricos, catálogo A-W, estimaciones PERT, precedencias, holguras, dos rutas críticas, Gantt relativo, calendario original y escenario restante, entregables por etapa, contratos de integración, modelo conceptual de datos, pruebas, equipo, presupuesto y riesgos.

## Resultados verificados

- 23 actividades de la pestaña enlazada, sin mezclar la pestaña alternativa «La actividad».
- Duración completa: 347/6 = 57,83 días hábiles.
- Ruta 1: A-B-C-H-J-K-O-Q-R-U-V-W.
- Ruta 2: A-B-C-H-J-K-L-P-Q-R-U-V-W.
- Suma de duraciones esperadas: 647/6 = 107,83 días-actividad.
- Suma de tiempos más probables: 102 días-actividad.
- La fila Total visible indica 98 y 103,5, respectivamente; ambas diferencias corresponden a W. La suma de varianzas de las 23 filas es 15,9167, que sí coincide con el total visible 15,9 al redondear. Se recomienda revisar los rangos y la fórmula de J25.
- Solo si A-F están realmente terminadas y G-W completamente pendientes, el escenario restante dura 43,50 días hábiles. No es una declaración de avance real ni una fecha comprometida.
- En la versión inicial el CSV externo estaba vacío. La actualización incorpora 24 intentos nuevos (11 correctos, 11 falsos rechazos y 2 falsas aceptaciones) y cuatro capturas de `Imagenes/`. La copia histórica local mantiene sus 45 intentos y 43 correctos, sin sumar el respaldo ni mezclar sesiones.
- Copias de los dos CSV y sus dos resúmenes: `evidencias-2026-11-13/`. La salida de `analizar.py` se conserva como texto. El programa original solo imprime el resumen; `incorporar_evidencias.py` exporta las mismas métricas a CSV.
- Las capturas de 16:02:21 y 16:02:28 muestran la misma última decisión, por lo que no se cuentan como dos intentos adicionales.

## Reproducir

Desde la raíz del repositorio:

```bash
python3 documentacion-integral/calcular_pert.py
```

Después, dentro de `documentacion-integral/`:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error plan-integral.tex
```

La compilación necesita los logos de `../img/`, LaTeX, biber y los paquetes indicados en el preámbulo. Tras compilar se copia el PDF al destino de lectura. Para actualizar desde Sheets, primero reemplazar la copia de origen por una lectura nueva de la misma pestaña y revisar las comprobaciones del script.

No se ejecutaron pruebas de cámara ni se instalaron dependencias en el prototipo externo. Se ejecutó el código original de análisis con la constante de ruta de `comun` aislada, para procesar exclusivamente los CSV sin importar los módulos de cámara. El informe diferencia código, evidencia histórica y propuestas pendientes.

## Método PERT y ruta crítica

PDF aparte que aplica, paso por paso, la «Guía Paso a Paso: Método PERT y Ruta Crítica» de Gestión de Proyectos de Software a las 23 actividades de la hoja del equipo: tabla de predecesoras, tres tiempos, TE y σ, estructura del nodo, recorrido hacia adelante y hacia atrás (con el cálculo de cada máx y mín), holguras, red de nodos resuelta en dos partes (A–K y K–W, ruta crítica en rojo) e interpretación.

- Fuente: `pert-ruta-critica.tex`. Tablas y red: `generar_pert_ruta.py`, que escribe `pert-guia/` a partir de `pert-hoja-fuente.json`.
- COCOMO básico e intermedio (modo orgánico) en el mismo PDF: tamaño por componente en `cocomo-tamano.json` (el facial está medido; los componentes QR son estimaciones de tres puntos por confirmar) y multiplicadores de esfuerzo con su razón. `generar_cocomo.py` escribe `cocomo/` (tablas y `cifras.tex`, que el texto usa como macros) y toma la duración de `pert-guia/resultados.json`.
- PDF para lectura: [pert-ruta-critica-escanea-y-entra.pdf](../output/pdf/pert-ruta-critica-escanea-y-entra.pdf).

```bash
python3 documentacion-integral/generar_pert_ruta.py
python3 documentacion-integral/generar_cocomo.py
cd documentacion-integral && latexmk -pdf pert-ruta-critica.tex
```
