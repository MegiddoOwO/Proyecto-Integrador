# Escanea y Entra: Proyecto Integrador

Documentación de investigación y de gestión del prototipo **Escanea y Entra**, un control de
acceso peatonal con códigos QR dinámicos para el Tecnológico de Estudios Superiores de Chalco
(TESCHA). Todo está escrito en LaTeX con formato APA 7.

El **sistema** (servidor, lector, panel y experimentos) vive en un repositorio aparte,
`escanea-y-entra`. Este repositorio documenta el problema, los objetivos, el método y la
planeación; la sección [Estado del sistema](#estado-del-sistema) resume lo que ya está
construido.

- **Carrera:** Ingeniería en Sistemas Computacionales, grupo 4751, turno vespertino.
- **Equipo:** Juan Esteban Anzures Campos, Daniel Arellano Palacios, Ian Alexis Flores Martínez,
  Miguel Ángel Jurado Delgadillo, Juan Fernando Reyes Arguello y Bryan Uriel Villegas Raymundo.
- **Materias:** Taller de Investigación I (Dra. Morales Rosales), avances de investigación
  (Omar Hetzael López Almonte) y Gestión de Proyectos de Software (Niza Lucero Alpízar Martínez).

Estado al 14 de diciembre de 2026.

## Pregunta y objetivo

> ¿Cómo cambian el tiempo de validación y la longitud de la fila en el acceso peatonal piloto
> del TESCHA cuando se usa un prototipo con códigos QR dinámicos durante el turno vespertino?

**Objetivo general:** evaluar el efecto de un prototipo con códigos QR dinámicos en el tiempo de
validación y la longitud de la fila del acceso peatonal piloto, para valorar su posible
integración en el plantel. Los objetivos específicos van del diagnóstico (observación, encuesta y
entrevistas) a la comparación entre la línea base y el piloto (`secciones/06-objetivos.tex`).

## Entregables

Cada entregable es un PDF aparte que reutiliza las secciones de `secciones/` mediante una
condicional (`\soloprotocolo`, `\solometodo`, …) definida en su archivo raíz.

| PDF | Fuente | Compilar | Contenido | Estado o fecha de entrega |
|---|---|---|---|---|
| `protocolo.pdf` | `protocolo.tex` | `latexmk -lualatex protocolo.tex` | Protocolo completo en el orden de la lista de cotejo, Arial 11 | Revisado contra la lista de cotejo |
| `trabajo.pdf` | `trabajo.tex` | `latexmk -pdf trabajo.tex` | Documento completo de trabajo (no se sube) | Compila sin errores |
| `objetivos.pdf` | `objetivos.tex` | `latexmk -pdf objetivos.tex` | Problema, objetivos, antecedentes y justificación | Versión con antecedentes de 2026 |
| `problema-objetivos.pdf` | `problema-objetivos.tex` | `latexmk -pdf problema-objetivos.tex` | Problema, pregunta, objetivos y justificación | 30 de septiembre |
| `justificacion.pdf` | `justificacion.tex` | `latexmk -pdf justificacion.tex` | Impacto, viabilidad y conclusión | 15 de octubre |
| `avances.pdf` | `avances.tex` | `latexmk -pdf avances.tex` | Avances y pruebas de banco del facial | 13 de octubre |
| `marco-teorico.pdf` | `marco-teorico.tex` | `latexmk -pdf marco-teorico.tex` | Marco teórico y ley de datos personales | 27 de octubre |
| `hipotesis.pdf` | `hipotesis.tex` | `latexmk -pdf hipotesis.tex` | Hipótesis de investigación | 12 de noviembre |
| `metodo.pdf` | `metodo.tex` | `latexmk -pdf metodo.tex` | Bosquejo del método y Apéndices A a G | 17 de noviembre |
| `cronograma.pdf` | `cronograma.tex` | `latexmk -pdf cronograma.tex` | Cronograma y presupuesto (4,100 pesos) | Fechas de campo por confirmar |
| Plan integral | `documentacion-integral/plan-integral.tex` | ver su `README.md` | Alcance, arquitectura, PERT, riesgos (v1.4, corte 13 nov) | Versión 1.4 |
| PERT y COCOMO | `documentacion-integral/pert-ruta-critica.tex` | ver su `README.md` | 23 actividades, ruta crítica, COCOMO básico e intermedio | Componentes QR estimados por confirmar |
| Documentación del sistema | `documentacion-sistema/documentacion-sistema.tex` | ver su `README.md` | Arquitectura, códigos, datos, facial, seguridad, pruebas y estado | 14 de diciembre |
| `Niza/Avance Niza.pdf` | `Niza/avance-niza.tex` | `cd Niza && latexmk -pdf avance-niza.tex` | Avance de Gestión de Proyectos | Alineado con la pregunta del protocolo |
| Documento completo | `documento-completo/documento-completo.tex` | ver su `README.md` | Todo junto: investigación, gestión, sistema y base de datos (191 páginas) | 14 de diciembre |

El protocolo necesita Arial instalada o visible para LuaLaTeX (`OSFONTDIR`); los demás documentos
usan pdfLaTeX con TeX Gyre Heros. Solo `trabajo.tex` se compila solo con el hook de Claude Code.

## Estado del sistema

Resumen del repositorio `escanea-y-entra` (último cambio: 10 de diciembre de 2026). Ahí están el
detalle, las especificaciones OpenSpec y las pruebas. La versión completa, con arquitectura,
modelo de datos y resultados de las pruebas, está en
[`documentacion-sistema/`](documentacion-sistema/README.md).

| Parte | Qué hace | Estado |
|---|---|---|
| Servidor | FastAPI y PostgreSQL: padrón, lectores, emisión y validación del QR, registro de cada intento y exportación | Implementado, con pruebas automáticas contra PostgreSQL |
| Página del estudiante | Inicio de sesión, aviso de privacidad y QR que se renueva (PWA) | Implementada; falta revisar el aviso con Control Escolar |
| Lector kiosco | Celular fijo que lee el QR, con cola sin conexión | Implementado; matriz de luz, brillo y distancia (CP-03) solo preliminar |
| Validación sin red | El celular del estudiante firma el código y el celular del guardia lo valida sin internet | Implementada; falta el turno simulado con voluntarios |
| Panel web | Ingresos, franjas, rechazos, revisión sin red, padrón, teléfonos y lectores | Implementado; falta la prueba con vigilancia (CP-15) |
| Credencial impresa | QR impreso que el guardia confirma | Probada |
| Pase de lista | Rol de profesor y pase de lista sin red con el mismo QR | Probado sin red |
| Reconocimiento facial | Segundo factor (`qr+facial`): enrolamiento en el panel y captura en el celular del guardia | Calibrado con 3 voluntarios (9 dic) y probado en el sistema; falta autorización de Control Escolar |
| Vida por profundidad | Dos celulares calibrados distinguen una cara real (33 a 46 mm de relieve) de una foto impresa (1 a 4 mm) | Experimento con 1 voluntario, fuera del piloto |
| Raspberry Pi | Servidor local con arranque automático, túnel y respaldos | Pospuesto: archivos listos, falta instalar |
| Torniquete | ESP32 y relé que abre solo tras una validación positiva | Pospuesto |
| Lector ESP32-CAM | Lector alternativo con el mismo contrato | Propuesto |

### Diferencias entre el protocolo y el sistema

El sistema avanzó más allá de lo que describen los documentos. Conviene decidir en equipo si se
actualiza el texto o si se deja como trabajo posterior al piloto:

- **Firma del código.** Los objetivos y el marco teórico hablan de QR firmados con HMAC
  (código `EYE1`, firmado por el servidor). El sistema conserva ese formato y agrega `EYE2`:
  cada teléfono firma con su propia llave ECDSA P-256 y el servidor guarda solo la pública.
- **Validación sin red.** El protocolo plantea que el lector consulta al servidor. En el piloto
  el lector es el celular del guardia y la entrada nunca espera a la red.
- **Torniquete.** El objetivo de construir el prototipo incluye la apertura del torniquete; en
  el sistema ese componente está pospuesto.
- **Facial.** En el protocolo es una prueba de banco (Apéndice E); en el sistema ya funciona
  como segundo factor, pendiente de autorización.

## Pendientes

De la investigación:

- Confirmar las fechas del trabajo de campo; deben coincidir en `16-bosquejo-metodo.tex`, el
  Apéndice D y `17-cronograma-presupuesto.tex`. El calendario actual pone el piloto del 9 al 15
  de diciembre y el análisis del 16 de diciembre al 15 de enero.
- Cotizar el presupuesto por componente (hoy solo el total de 4,100 pesos).
- Redactar la hipótesis nula cuando se defina la prueba estadística (está comentada en
  `secciones/15-hipotesis.tex`).
- Cargar el bosquejo del método en el cuerpo de `trabajo.tex`.

Del sistema (en orden, según `docs/pruebas-manuales.md` del otro repositorio):

- Prueba de vigilancia con el panel (CP-15) y matriz de iluminación (CP-03).
- Carga de la página del estudiante en un celular real (CP-13) y despliegue en la Raspberry Pi.
- Turno simulado sin red con unos 20 voluntarios.
- Revisión del aviso de privacidad y autorización del facial con Control Escolar.

## Estructura

```
trabajo.tex              preámbulo, portada y orden de las secciones (sin texto)
protocolo.tex, *.tex     raíces de cada entregable; definen su condicional y cargan trabajo.tex
secciones/               una sección por archivo (00-introduccion … 17-cronograma-presupuesto)
apendices/               Apéndices A (encuesta) a G (consentimiento)
tablas/                  tablas retiradas, guardadas como módulos (ver tablas/README.md)
documentacion-integral/  plan integral, PERT, COCOMO y sus scripts
documentacion-sistema/   documentación técnica del sistema construido
documento-completo/      todo el proyecto en un PDF, con la base de datos (generar.py)
Niza/                    Gestión de Proyectos de Software (ver Niza/README.md)
evidencias/              CSV, código y capturas del facial con su procedencia
scripts/                 búsqueda en OpenAlex y resúmenes del facial
citas.bib                todas las referencias (biblatex-apa)
img/                     logos
```

Las reglas de escritura (español, `\tescha{}`, citas solo desde `citas.bib`, no inventar
fuentes) y la descripción detallada de cada archivo están en [`CLAUDE.md`](CLAUDE.md). Las
excepciones de la escuela al formato APA están en [`APA-PURO.md`](APA-PURO.md).

## Trabajo en equipo

Cada quien trabaja en una rama y edita solo los archivos de su sección. Los cambios en
`trabajo.tex` y `citas.bib` se avisan al equipo, porque todos los entregables dependen de ellos.
