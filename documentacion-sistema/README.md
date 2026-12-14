# Documentación del sistema

Documentación técnica de Escanea y Entra tal como está construido al 14 de diciembre de 2026:
arquitectura, decisiones de diseño, formatos de código (`EYE1`, `EYE2`, `EYE3`) y orden de
validación, validación sin conexión, modelo de datos, reconocimiento facial y su calibración,
seguridad y datos personales, despliegue, pruebas manuales, estado de cada componente y relación
con el protocolo.

- PDF: `documentacion-sistema.pdf` (12 páginas).
- Fuente: `documentacion-sistema.tex`. Usa `../citas.bib` y los logos de `../img/`.
- Origen de los datos: el repositorio `escanea-y-entra` (`README.md`, `docs/arquitectura.md`,
  `docs/decisiones/`, `docs/trazabilidad.md`, `docs/pruebas-manuales.md` y
  `servidor/app/modelos.py`), en su estado del 10 de diciembre de 2026.

## Compilar

Desde esta carpeta:

```
latexmk -pdf documentacion-sistema.tex
```

## Actualizar

Cuando cambie el sistema, revisar sobre todo las tablas de estado y de pruebas manuales y la
sección «Relación con el protocolo», y cambiar la fecha de la portada y del propósito.
