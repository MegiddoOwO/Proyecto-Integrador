# Base de datos del sistema de asistencia QR

## Tecnológico de Estudios Superiores de Chalco (TESCHA)

Funciones generales y diccionario de datos. Documento de planeación, 20 de noviembre de 2026.

Todo lo que se describe aquí está en planeación: la base de datos todavía no se construye. El documento forma parte de un proyecto de investigación sobre la deserción estudiantil en el TESCHA y se actualizará conforme avance el diseño.

**Índice**

  



































































































# **Resumen**

La base de datos está pensada para que el TESCHA detecte a tiempo a los estudiantes en riesgo de deserción y aprenda qué acciones los retienen. Registrará lo que se espera de cada estudiante (calendario, plan de estudios, inscripciones) y lo que realmente pasa (entradas a la escuela, asistencia a clase, entregas y calificaciones por unidad), escuchará al estudiante con encuestas, y cada noche convertirá todo en alertas para tutoría y en datos listos para análisis e inteligencia artificial, sin exponer la identidad de nadie.

Como no existe un historial de generaciones anteriores, la detección empezará con reglas claras tomadas del Manual de Lineamientos Académico-Administrativos del TecNM, del Reglamento de Estudiantes del TESCHA y de la asistencia. Cuando se acumulen una o dos generaciones, la misma capa analítica servirá para entrenar un modelo, porque guardará las características de cada semana y la etiqueta de lo que pasó después.

  - 61 tablas: 46 de operación y 15 de análisis.
  - Una sola base PostgreSQL con dos esquemas: **public**, para la operación, y **analitica**, para el análisis, sin nombres ni matrículas.
  - Los guardias registrarán la entrada con su propio celular; los profesores pasarán lista con su celular o, si lo prefieren, con una aplicación de escritorio.
  - La credencial del estudiante será estática en la primera versión; la credencial dinámica queda documentada para una etapa posterior.
  - 9 reglas de alerta iniciales, ajustables por la coordinación de tutorías.

# **Contexto y alcance**

## **Para qué se construye**

El TESCHA forma parte del Tecnológico Nacional de México (TecNM) e imparte ingenierías en turnos matutino y vespertino. La deserción rara vez se decide en un día: suele anunciarse con faltas, entregas que no llegan, unidades reprobadas o un estudiante que deja de sentirse parte de su grupo. El sistema busca que esas señales lleguen a tiempo a quien puede actuar, que es el tutor, y que quede registro de lo que se hizo para saber qué funciona.

## **Qué abarca**

  - Registro de la entrada a la escuela, hecho por los guardias con su celular.
  - Pase de lista y registro de actividades y entregas, hechos por los profesores.
  - Trayectoria académica conforme al reglamento: unidades, oportunidades, tipo de curso, estatus y bajas.
  - Contexto del estudiante con indicadores y encuestas que pueda contestar sin miedo.
  - Tutorías: alertas, intervenciones, canalizaciones y su resultado.
  - Una capa de análisis seudonimizada, lista para minería de datos y, más adelante, inteligencia artificial.

## **Qué queda para etapas posteriores**

  - La interfaz para tutores y coordinación; en la primera etapa la información se consultará directamente.
  - El entrenamiento de modelos de inteligencia artificial, que necesita al menos una o dos generaciones de datos.
  - La credencial dinámica del estudiante.
  - La integración automática con otros sistemas de control escolar.

## **Supuestos de trabajo**

  - Cada acceso a la escuela tendrá un guardia que escanee las credenciales.
  - Los profesores llevan hoy sus calificaciones en hojas propias o en papel, y las registrarán en este sistema.
  - No siempre habrá internet en la entrada ni en los salones, así que todo debe poder capturarse sin conexión.
  - Los horarios de cada turno, la tolerancia de entrada y el calendario oficial se cargarán cuando el TESCHA los confirme.

# **Funciones generales**

## **De dónde vienen los datos y a dónde van**

Cuatro fuentes alimentarán la operación: los guardias en la entrada, con su propio celular; los profesores, con su celular o su computadora; control escolar, con plantillas; y los estudiantes, con la página de encuestas. Guardias y profesores podrán trabajar sin internet. Cada noche un recalculo construirá la capa analítica, sobre la que corren las reglas de alerta; de ahí saldrán las alertas para tutorías y las exportaciones para análisis, mientras los celulares reciben el padrón para trabajar sin conexión. Toda la base queda bajo una capa de seguridad: roles por carrera, seudónimos y bitácora de consultas.

*Figura 1. Panorama: fuentes, base de datos y consumidores. En verde, la ruta de los datos a la alerta.*

## **Bloques funcionales**

La base se organiza en seis capas. Cada una se apoya en las de abajo: sin padrón y calendario no se sabe qué se esperaba, sin registros diarios no hay señales, y sin todo lo anterior la capa analítica no puede anticipar quién está en riesgo.

*Figura 2. Bloques funcionales, de la base a la acción. La capa analítica es la que anticipa la deserción.*

|  |  |  |
| :-: | :-: | :-: |
| \*\*Capa\*\* | \*\*Qué hace\*\* | \*\*Tablas\*\* |
| L6 Tutorías | Actuar a tiempo y medir qué acciones funcionan. | 6 |
| L5 Capa analítica | Anticipar la deserción con datos sin identidad. | 15 |
| L4 Contexto del alumno | Escuchar al estudiante: indicadores y encuestas. | 8 |
| L3 Trayectoria y campo | Registrar lo que pasa cada día y la historia académica. | 12 |
| L2 Padrón, calendario y plan | Saber qué se espera de cada estudiante. | 12 |
| L1 Seguridad y acceso | Proteger los datos y dejar rastro de cada consulta. | 8 |

## **Funciones de la base de datos**

|  |  |  |
| :-: | :-: | :-: |
| \*\*Función\*\* | \*\*Qué resuelve\*\* | \*\*Dónde vive\*\* |
| Identificar a cada persona | Credencial QR firmada, estática en la primera versión, que el celular del guardia o del profesor valida sin internet; se repone ante extravío. | personas, credenciales |
| Registrar sin conexión | Escaneos y capturas con un identificador generado en el celular. No se editan: una corrección es un registro nuevo. | eventos\\\_puerta, asistencias, entregas, calificaciones\\\_unidad |
| Sincronizar sin duplicar | Reenviar un lote no duplica, se corrige el reloj del celular y cada dispositivo recibe sólo lo que le toca. | dispositivos, bitacora |
| Saber qué se esperaba | Calendario, turnos, horarios e inscripciones dicen qué días y clases debía cumplir cada estudiante. | dias\\\_calendario, turnos, horarios, inscripciones |
| Seguir la trayectoria académica | Unidades en primera y segunda oportunidad, cursos ordinario, de repetición y especial, modalidad, estatus y causas de baja. | inscripciones, calificaciones\\\_unidad, estatus\\\_alumno |
| Escuchar al estudiante | Datos de contexto y encuestas mixtas, sin preguntas invasivas. | indicadores, valores\\\_indicador, encuestas, respuestas |
| Alertar y dar seguimiento | Reglas versionadas generan alertas; el tutor interviene y registra el resultado. | reglas\\\_alerta, alertas, intervenciones |
| Proteger y dejar rastro | Roles por carrera, responsable de cada celular, seudónimos para el análisis y bitácora de cada consulta. | usuarios, dispositivos, seudonimos, accesos\\\_datos |
| Preparar para análisis e IA | Hechos, características semanales a fecha de corte y etiquetas de deserción, exportables a Parquet. | esquema analitica |

## **Un día en la base de datos**

1.  Al inicio de cada turno, el guardia escanea las credenciales con su celular. Aunque no haya internet, cada entrada queda guardada en el teléfono como un evento de puerta.
2.  En clase, el profesor abre la sesión y pasa lista con su celular o su computadora; al cerrarla, quien no se registró queda con falta automática.
3.  Cuando hay conexión, cada dispositivo envía lo capturado y recibe el padrón y el calendario actualizados.
4.  Al terminar una unidad, el profesor sube la plantilla con las calificaciones de su grupo.
5.  En la noche se recalcula la capa analítica y se evalúan las reglas; un estudiante con tres días seguidos de falta genera una alerta.
6.  El tutor ve la alerta, habla con el estudiante y registra la intervención; semanas después registra cómo siguió.
7.  Al cerrar la reinscripción del semestre siguiente, cada estudiante recibe su etiqueta: continuó, se dio de baja o no se reinscribió.

# **Registro en la entrada con el celular del guardia**

No habrá kioscos ni equipos fijos en la entrada: cada guardia escaneará las credenciales con su propio celular. Como se trata de teléfonos personales, la aplicación tratará los datos con cuidado especial.

  - **Datos mínimos.** El celular del guardia sólo guarda id, nombre, apellidos, matrícula, estado y versión de la credencial de cada persona, más los turnos y el calendario. Nada académico, de encuestas ni de tutoría.
  - **Base cifrada y aplicación bloqueada.** Los datos locales van cifrados y la aplicación pide PIN o huella al abrirse, así un teléfono prestado o perdido no expone el padrón.
  - **Borrado al revocar.** Si el guardia deja la escuela o pierde el teléfono, se revoca su dispositivo; en la siguiente conexión la aplicación borra el padrón y el acceso. Las entradas pendientes se envían antes si hay internet.
  - **Responsable de cada celular.** Cada dispositivo queda ligado al guardia que lo usa, de modo que cada entrada registrada se puede atribuir a quien la escaneó.
  - **Sin internet.** La validación de la credencial ocurre en el propio celular; las entradas se envían cuando hay conexión, sin duplicarse.
  - **Lecturas repetidas.** Si la misma credencial se escanea varias veces en dos minutos, sólo cuenta la primera.

Usar teléfonos personales para una función institucional requiere una política del TESCHA que lo autorice y que informe a los guardias qué datos guarda la aplicación, para qué y cuándo se borran. Ver la sección Marco normativo y lineamientos.

# **Credencial del estudiante**

## **Primera versión: credencial estática**

Cada persona tendrá una credencial con un código QR impreso. El código contiene un identificador, la versión de la credencial y una firma digital del servidor, con la forma AQR1.\<id\>.\<versión\>.\<firma\>. El celular del guardia o del profesor verifica la firma sin internet y busca a la persona en su padrón local: si la versión no coincide con la vigente, la credencial fue repuesta y ya no se acepta. Esto es congruente con el artículo 142 del Reglamento de Estudiantes, que define la credencial como personal e intransferible y obliga a exhibirla cuando se requiera.

Su límite es que una foto o una copia del código funciona igual que el original. Se mitiga mostrando al guardia el nombre de la persona para que lo compare, reponiendo la credencial (lo que invalida la anterior) e ignorando lecturas repetidas.

## **Etapa posterior: credencial dinámica**

En una segunda etapa, que está en negociación, el estudiante mostraría en su propio celular un código que cambia cada pocos segundos, firmado con una marca de tiempo corta, de modo que una captura de pantalla deja de servir casi de inmediato. El modelo de datos ya lo admite sin cambios: la verificación por firma y la versión de la credencial sirven para ambas.

|  |  |  |
| :-: | :-: | :-: |
| \*\*Aspecto\*\* | \*\*Estática (primera versión)\*\* | \*\*Dinámica (etapa posterior)\*\* |
| Dónde está el código | Impreso en la credencial. | En el celular del estudiante. |
| Validación sin internet | Sí, con la firma. | Sí, con la firma y relojes razonablemente sincronizados. |
| Foto o copia del código | Funciona igual que el original. | Deja de servir en segundos. |
| Qué necesita el estudiante | Sólo su credencial. | Celular con batería y la aplicación o página del estudiante. |
| Esfuerzo de implementación | Bajo; ya está diseñada. | Medio; requiere la aplicación del estudiante. |

# **Convenciones**

Estas reglas se repiten en todas las tablas; conocerlas ahorra leer cada columna. Los términos y las reglas de nombres se explican en el Anexo A.

|  |  |
| :-: | :-: |
| \*\*Convención\*\* | \*\*Significado\*\* |
| Nombres | Todo en español, sin acentos ni ñ en los identificadores y con palabras unidas por guion bajo; tablas en plural. |
| Llaves | Los catálogos que administra el servidor usan números enteros. Lo que se captura en campo usa un identificador único generado en el celular, para que reenviar nunca duplique. |
| seq\\\_servidor | Contador que indica qué cambió desde la última sincronización. Lo asigna la base en cada alta o cambio de una tabla que llega a los dispositivos. |
| hora\\\_dispositivo y hora\\\_corregida | La hora según el reloj del celular y la hora real, ajustada con el desfase medido al sincronizar. |
| registrado\\\_en y recibido\\\_en | Cuándo lo supo el servidor. Las características a fecha de corte sólo usan lo recibido hasta esa fecha. |
| version y actualizado\\\_en | En registros editables gana la versión más reciente; las demás quedan en la bitácora. |
| desde, hasta y vigente\\\_desde | Vigencias: grupo, tutor, estatus e indicadores guardan historia en lugar de sobrescribir. |
| activo, fecha\\\_baja y eliminado\\\_en | Las bajas no borran filas, para que el historial siga completo. |
| Registros inmutables | Eventos de puerta, asistencias, estatus y bitácoras no se editan: una corrección es un registro nuevo. |
| seudonimo | Identificador aleatorio por persona. Es la única identidad que existe en la capa analítica. |

# **Diccionario de datos**

Cada tabla incluye su propósito y una ficha con su llave, a qué dispositivos se envía en la sincronización y quién la escribe. Después vienen sus columnas y, cuando aplica, sus reglas. Los tipos son de PostgreSQL; en la columna Nulo, *sí* indica que la columna puede quedar vacía.

## **L2 Padrón, calendario y plan de estudios**

Lo que la escuela define antes de que empiece el semestre: quiénes son, qué días hay clases, a qué hora se entra y qué materias forman cada plan. De aquí sale todo lo que se espera de un alumno.

### **periodos**

Periodos escolares, semestrales o de verano. Fijan el rango del calendario y la fecha en que cierra la reinscripción, que es cuando se sabe quién no volvió.

**Llave:** id (integer)    **Se envía a:** profesor, admin    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| nombre | varchar(80) | no | Nombre único, por ejemplo Ago-Dic 2026. |
| tipo | varchar(10) | no | semestral o verano. |
| fecha\\\_inicio | date | no | Primer día del periodo. |
| fecha\\\_fin | date | no | Último día; no puede ser anterior al inicio. |
| fecha\\\_cierre\\\_reinscripcion | date | sí | Sólo periodos semestrales. Después de esta fecha se marca no\\\_reinscrito a quien no volvió. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Nombre único.
  - fecha\_fin mayor o igual a fecha\_inicio.

  

### **dias\_calendario**

Un registro por fecha con su tipo. Es lo que permite distinguir una falta de un día sin clases.

**Llave:** fecha (date)    **Se envía a:** todos los dispositivos    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| fecha | date | no | Llave primaria; una fecha no se repite. |
| periodo\\\_id | integer | no | Periodo al que pertenece (periodos). |
| tipo | varchar(12) | no | clases, inhabil, vacaciones, evaluacion o suspension. Sólo clases y evaluacion obligan a asistir. |
| descripcion | varchar(120) | sí | Por ejemplo Día de la Independencia. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - La generación de un periodo crea lunes a viernes como clases; los fines de semana no tienen registro.
  - Después se marcan fechas o rangos con otro tipo.

  

### **turnos**

Turnos de la escuela con su hora de entrada. Definen cuándo una entrada cuenta como retardo.

**Llave:** id (integer)    **Se envía a:** todos los dispositivos    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| nombre | varchar(40) | no | Nombre único: matutino, vespertino. |
| hora\\\_entrada | time | no | Hora oficial de entrada del turno. |
| tolerancia\\\_min | smallint | no | Minutos después de la hora de entrada que todavía cuentan como presente. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

  

### **grupos**

Grupos de un periodo, cada uno en un turno.

**Llave:** id (integer)    **Se envía a:** profesor, admin    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| periodo\\\_id | integer | no | Periodo del grupo (periodos). |
| grado | varchar(20) | no | Grado o semestre del grupo. |
| seccion | varchar(20) | no | Letra o clave de sección. |
| turno\\\_id | integer | no | Turno del grupo (turnos). |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Único por periodo, grado, sección y turno.

  

### **carreras**

Carreras que ofrece la escuela.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| clave | varchar(10) | no | Clave única, por ejemplo ISIC. |
| nombre | varchar(160) | no | Nombre completo de la carrera. |

  

### **planes\_estudio**

Planes de estudio de cada carrera. El total de créditos permite medir el avance del alumno.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| carrera\\\_id | integer | no | Carrera del plan (carreras). |
| clave | varchar(30) | no | Clave única del plan, por ejemplo ISIC-2010-224. |
| creditos\\\_totales | smallint | no | Créditos necesarios para egresar, por ejemplo 260. |
| vigente | boolean | no | Si se sigue ofreciendo a nuevo ingreso. |

  

### **materias**

Catálogo de materias con la estructura del TecNM. El número de unidades viene del temario y no depende de las horas.

**Llave:** id (integer)    **Se envía a:** profesor, admin    **La escriben:** administración, con el CSV extraído de los programas oficiales

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| clave | varchar(40) | no | Clave oficial única, por ejemplo AED-1285. |
| nombre | varchar(160) | no | Nombre de la materia. |
| horas\\\_teoria | smallint | no | Primer número del SATCA. |
| horas\\\_practica | smallint | no | Segundo número del SATCA. |
| creditos | smallint | no | Tercer número del SATCA. |
| unidades | smallint | no | Temas del programa, cada uno evaluado como competencia. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Clave única.
  - unidades mayor o igual a 1.

  

### **unidades\_materia**

Los temas de cada materia. Permiten ligar actividades y calificaciones a la unidad correcta.

**Llave:** id (integer)    **Se envía a:** profesor, admin    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| materia\\\_id | integer | no | Materia (materias). |
| numero | smallint | no | Número de la unidad, de 1 al total de unidades de la materia. |
| tema | varchar(200) | sí | Nombre del tema según el programa. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Única por materia y número.
  - No puede existir una unidad mayor al número de unidades de la materia.

  

### **reticula**

Qué materias forman cada plan y en qué semestre se sugieren. Una materia común puede estar en varios planes.

**Llave:** plan\_id + materia\_id    **Se envía a:** no se sincroniza    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| plan\\\_id | integer | no | Plan (planes\\\_estudio); parte de la llave. |
| materia\\\_id | integer | no | Materia (materias); parte de la llave. |
| semestre | smallint | no | Semestre sugerido en ese plan. |
| especialidad | varchar(120) | sí | Especialidad a la que pertenece, si aplica. |

  

### **cursos**

Una materia impartida a un grupo por un profesor en un periodo.

**Llave:** id (integer)    **Se envía a:** profesor, admin    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| periodo\\\_id | integer | no | Periodo (periodos). |
| grupo\\\_id | integer | no | Grupo (grupos); debe ser del mismo periodo. |
| materia\\\_id | integer | no | Materia (materias). |
| profesor\\\_id | bigint | no | Persona de tipo profesor (personas). |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Único por periodo, grupo y materia.
  - Índice por profesor\_id.

  

### **horarios**

Bloques semanales de cada curso. Junto con el calendario generan las clases programadas.

**Llave:** id (integer)    **Se envía a:** profesor, admin    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| curso\\\_id | integer | no | Curso (cursos). |
| dia\\\_semana | smallint | no | Día ISO: 1 lunes a 7 domingo. |
| hora\\\_inicio | time | no | Hora de inicio. |
| hora\\\_fin | time | no | Hora de fin; posterior al inicio. |
| aula | varchar(40) | sí | Salón. |
| eliminado\\\_en | timestamptz | sí | Baja del bloque sin borrar la fila. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

  

### **personas**

Toda persona con credencial: alumnos, profesores y personal. Es la única tabla con nombre y matrícula; la capa analítica nunca los copia.

**Llave:** id (bigint)    **Se envía a:** todos los dispositivos; a los celulares de guardias sólo id, nombre, apellidos, matrícula, activo y versión de credencial    **La escriben:** administración, importación CSV

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador; va dentro del QR. |
| tipo | varchar(10) | no | alumno, profesor o personal. |
| matricula | varchar(40) | no | Matrícula o número de empleado; única. |
| nombre | varchar(120) | no | Nombre o nombres. |
| apellidos | varchar(120) | no | Apellidos. |
| activo | boolean | no | false indica baja; la fila nunca se borra. |
| version\\\_credencial | integer | no | Versión vigente del QR; sube al reponer la credencial. |
| creado\\\_en | timestamptz | no | Alta. |
| actualizado\\\_en | timestamptz | no | Último cambio. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Matrícula única.
  - version\_credencial mayor o igual a 1.

  

## **L3 Trayectoria y registros de campo**

Lo que realmente pasa con cada alumno: su grupo, sus reinscripciones, cada materia que cursa y en qué oportunidad, sus calificaciones por unidad y su estatus. También lo que se captura en la entrada, con el celular del guardia, y en el salón, con o sin internet. De aquí sale la etiqueta de deserción que aprenderá la IA.

### **alumnos**

Datos académicos de cada persona de tipo alumno.

**Llave:** persona\_id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** administración, importación CSV

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| persona\\\_id | bigint | no | Persona (personas); llave primaria. |
| plan\\\_id | integer | no | Plan de estudios (planes\\\_estudio). |
| periodo\\\_ingreso\\\_id | integer | no | Periodo de ingreso (periodos); es la cohorte para el análisis. |
| tipo\\\_ingreso | varchar(15) | no | nuevo\\\_ingreso, reingreso, traslado, equivalencia o convalidacion. |
| modalidad | varchar(14) | no | escolarizada o semipresencial. Fija el plazo máximo para egresar: 12 o 16 periodos semestrales (art. 126 del reglamento). |
| registrado\\\_en | timestamptz | no | Cuándo lo supo el servidor. |

  

### **alumnos\_grupo**

A qué grupo pertenece el alumno en cada fecha. Si cambia de grupo, sus registros anteriores se quedan con el grupo de entonces.

**Llave:** id (bigint)    **Se envía a:** puerta, admin    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (alumnos). |
| grupo\\\_id | integer | no | Grupo (grupos). |
| desde | date | no | Inicio de la pertenencia. |
| hasta | date | sí | Fin; vacío mientras siga vigente. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Un alumno no puede tener dos grupos vigentes en la misma fecha (restricción de exclusión).

  

### **reinscripciones**

Cada periodo en que el alumno se reinscribe. Su ausencia después del cierre es la señal de abandono.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** administración, importación CSV

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (alumnos). |
| periodo\\\_id | integer | no | Periodo (periodos). |
| semestre | smallint | no | Semestre que cursa en ese periodo. |
| registrado\\\_en | timestamptz | no | Cuándo lo supo el servidor. |

**Reglas**

  - Única por alumno y periodo.
  - La carga en créditos se calcula con las inscripciones no dadas de baja.

  

### **inscripciones**

Cada materia que cursa un alumno, con la oportunidad del TecNM en que la cursa y su resultado.

**Llave:** id (bigint)    **Se envía a:** profesor, admin    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (personas). |
| curso\\\_id | integer | no | Curso (cursos). |
| fecha\\\_alta | date | no | Por omisión, el día de la inscripción. |
| fecha\\\_baja | date | sí | Baja parcial; la materia queda sin calificación. |
| tipo\\\_curso | varchar(10) | no | ordinario (1.ª vez), repeticion (2.ª) o especial (3.ª y última). Por omisión ordinario. |
| modalidad | varchar(14) | no | presencial o semipresencial; repetición y especial sólo presencial. |
| resultado | varchar(14) | no | en\\\_curso, acreditada, no\\\_acreditada o baja\\\_parcial. |
| calificacion\\\_final | smallint | sí | Promedio entero de las unidades en su mejor oportunidad (0.5 o más sube al entero siguiente, arts. 37 y 42 del reglamento), sólo si todas llegan a 70; vacío equivale a NA. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Única por alumno y curso.
  - Reprobar un curso especial propone una baja definitiva.

  

### **calificaciones\_unidad**

La calificación de cada unidad en primera y segunda oportunidad. Es de las señales más fuertes de riesgo, por eso se guarda el número aunque sea menor a 70.

**Llave:** id (uuid)    **Se envía a:** profesor (sus cursos), admin    **La escriben:** profesor, con la plantilla CSV o la app

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | uuid | no | Identificador; puede generarlo el dispositivo. |
| inscripcion\\\_id | bigint | no | Inscripción (inscripciones). |
| unidad | smallint | no | Número de unidad dentro de la materia. |
| oportunidad | smallint | no | 1 primera, 2 segunda. |
| calificacion | smallint | no | 0 a 100; la unidad se alcanza con 70. |
| dispositivo\\\_id | uuid | sí | Dispositivo, si llegó por sincronización. |
| usuario\\\_id | integer | sí | Usuario, si llegó por plantilla o API. |
| version | integer | no | Versión de la captura; gana la mayor. |
| actualizado\\\_en | timestamptz | no | Hora de la captura, corregida. |
| registrado\\\_en | timestamptz | no | Cuándo lo supo el servidor. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Única por inscripción, unidad y oportunidad.
  - La segunda oportunidad sólo se acepta si la primera fue menor a 70.
  - La unidad no puede pasar del número de unidades de la materia.

  

### **estatus\_alumno**

Historial del estatus del alumno con causas de baja. Es la etiqueta que aprenderá la IA.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** servicios escolares; procesos que proponen

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (alumnos). |
| estatus | varchar(16) | no | activo, baja\\\_temporal, baja\\\_definitiva, no\\\_reinscrito, egresado o titulado. |
| desde | date | no | Inicio del estatus. |
| hasta | date | sí | Fin; vacío mientras siga vigente. |
| causa | varchar(30) | sí | Causa reglamentaria (art. 126): curso\\\_especial\\\_no\\\_acreditado, plazo\\\_maximo\\\_agotado (12 o 16 periodos según la modalidad), disciplina o voluntaria (la pide por motivos personales). |
| motivo | varchar(16) | sí | Motivo declarado: economico, academico, laboral, salud, cambio\\\_escuela, personal, sin\\\_contacto u otro. |
| estado | varchar(10) | no | propuesto o confirmado. Lo que genera un proceso nace propuesto. |
| nota | text | sí | Comentario de quien registra. |
| confirmado\\\_por | integer | sí | Usuario que confirmó (usuarios). |
| registrado\\\_en | timestamptz | no | Cuándo lo supo el servidor. |

**Reglas**

  - Inmutable: una corrección es un registro nuevo.
  - Toda baja lleva causa.

  

### **justificantes**

Ausencias justificadas por rango de fechas, con el justificante oficial que emite el Tecnológico (art. 36 del reglamento). Convierten faltas a la escuela y a clase en justificadas.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** tutoría, administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (personas). |
| desde | date | no | Primer día justificado. |
| hasta | date | no | Último día; no anterior a desde. |
| motivo | varchar(300) | no | Motivo del justificante. |
| aprobado\\\_por | varchar(120) | sí | Quién lo aprobó. |
| creado\\\_en | timestamptz | no | Alta. |

  

### **eventos\_puerta**

Cada entrada o salida que un guardia escanea con su celular en la entrada de la escuela. No se edita nunca.

**Llave:** id (uuid)    **Se envía a:** no se sincroniza    **La escriben:** el guardia, con su celular

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | uuid | no | Generado en el dispositivo; reenviar no duplica. |
| persona\\\_id | bigint | no | Persona (personas). |
| dispositivo\\\_id | uuid | no | Celular del guardia que escaneó (dispositivos); identifica al guardia responsable. |
| sentido | varchar(7) | no | entrada o salida. |
| origen | varchar(6) | no | qr o manual. |
| hora\\\_dispositivo | timestamptz | no | Hora según el reloj del celular. |
| hora\\\_corregida | timestamptz | no | Hora real, ajustada con el desfase medido. |
| recibido\\\_en | timestamptz | no | Cuándo llegó al servidor. |

**Reglas**

  - Índice por persona\_id y hora\_corregida.

  

### **sesiones\_clase**

Una clase concreta: curso y fecha. Se abre al pasar lista y se cierra al terminar.

**Llave:** id (uuid)    **Se envía a:** profesor (sus cursos), admin    **La escriben:** app del profesor

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | uuid | no | Generado en el dispositivo. |
| curso\\\_id | integer | no | Curso (cursos). |
| fecha | date | no | Fecha de la clase. |
| iniciada\\\_en | timestamptz | no | Hora de apertura, corregida. |
| terminada\\\_en | timestamptz | sí | Hora de cierre; vacía si sigue abierta. |
| abierta\\\_por | bigint | no | Profesor (personas). |
| dispositivo\\\_id | uuid | no | Dispositivo (dispositivos). |
| tema | varchar(200) | sí | Tema de la clase. |
| version | integer | no | Versión; gana la mayor. |
| actualizado\\\_en | timestamptz | no | Último cambio, corregido. |
| recibido\\\_en | timestamptz | no | Cuándo llegó al servidor. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Índice por curso\_id y fecha.

  

### **asistencias**

Cada marca del pase de lista. No se edita: una corrección es otra marca que apunta a la original.

**Llave:** id (uuid)    **Se envía a:** profesor (sus cursos), admin    **La escriben:** app del profesor

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | uuid | no | Generado en el dispositivo. |
| sesion\\\_id | uuid | no | Sesión (sesiones\\\_clase). |
| alumno\\\_id | bigint | no | Alumno inscrito (personas). |
| estado | varchar(12) | no | presente, retardo, falta o justificada. |
| metodo | varchar(6) | no | qr, manual o auto (falta generada al cerrar la sesión). |
| corrige\\\_a | uuid | sí | Marca que corrige, del mismo alumno y sesión; la vigente es la más reciente. |
| nota | varchar(200) | sí | Comentario. |
| dispositivo\\\_id | uuid | no | Dispositivo (dispositivos). |
| hora\\\_dispositivo | timestamptz | no | Hora según el dispositivo. |
| hora\\\_corregida | timestamptz | no | Hora real. |
| recibido\\\_en | timestamptz | no | Cuándo llegó al servidor. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Índices por sesión y alumno, y por alumno.

  

### **actividades**

Tareas, exámenes, prácticas y proyectos de un curso, cada uno ligado opcionalmente a una unidad.

**Llave:** id (uuid)    **Se envía a:** profesor (sus cursos), admin    **La escriben:** app del profesor

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | uuid | no | Generado en el dispositivo. |
| curso\\\_id | integer | no | Curso (cursos); no puede cambiar. |
| unidad | smallint | sí | Unidad de la materia. |
| titulo | varchar(200) | no | Título. |
| tipo | varchar(10) | no | tarea, examen, practica, proyecto u otra. |
| descripcion | text | sí | Instrucciones. |
| fecha\\\_asignacion | date | no | Cuándo se asignó. |
| fecha\\\_limite | timestamptz | sí | Límite de entrega. |
| puntaje\\\_maximo | numeric(6,2) | no | Por omisión 10; mayor a 0. |
| ponderacion | numeric(6,3) | no | Por omisión 1. |
| creada\\\_por | bigint | no | Profesor del curso (personas). |
| eliminado\\\_en | timestamptz | sí | Baja sin borrar. |
| version | integer | no | Versión; gana la mayor. |
| actualizado\\\_en | timestamptz | no | Último cambio. |
| recibido\\\_en | timestamptz | no | Cuándo llegó al servidor. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

  

### **entregas**

La entrega de cada alumno en cada actividad. Si dos dispositivos la registran sin conexión, el servidor las fusiona.

**Llave:** id (uuid)    **Se envía a:** profesor (sus cursos), admin    **La escriben:** app del profesor

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | uuid | no | Generado en el dispositivo. |
| actividad\\\_id | uuid | no | Actividad (actividades). |
| alumno\\\_id | bigint | no | Alumno (personas). |
| estado | varchar(12) | no | a\\\_tiempo, tarde o no\\\_entregada; lo calcula el servidor contra fecha\\\_limite. |
| entregada\\\_en | timestamptz | sí | Vacía si no entregó. |
| calificacion | numeric(6,2) | sí | No mayor al puntaje máximo. |
| comentario | text | sí | Retroalimentación. |
| dispositivo\\\_id | uuid | no | Dispositivo (dispositivos). |
| version | integer | no | Versión; gana la mayor. |
| actualizado\\\_en | timestamptz | no | Último cambio. |
| recibido\\\_en | timestamptz | no | Cuándo llegó al servidor. |
| seq\\\_servidor | bigint | no | Cursor de la recepción incremental; lo asigna un trigger en cada alta o cambio. |

**Reglas**

  - Única por actividad y alumno.

  

## **L4 Contexto del alumno**

Lo que no aparece en la asistencia ni en las calificaciones: beca, adeudos, trabajo, traslado e intención de seguir. Se registra con un catálogo de indicadores que crece sin cambiar el esquema, y con encuestas que el alumno contesta sin miedo.

### **indicadores**

Catálogo de datos adicionales. Agregar un dato nuevo es agregar una fila aquí, sin cambiar la estructura de la base ni el código.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| clave | varchar(60) | no | Clave única, por ejemplo horas\\\_trabajo\\\_semana. |
| nombre | varchar(120) | no | Nombre para mostrar. |
| descripcion | text | sí | Qué mide y cómo se obtiene. |
| tipo | varchar(10) | no | numero, booleano, opcion o texto. |
| opciones | jsonb | sí | Valores válidos cuando el tipo es opcion. |
| unidad | varchar(20) | sí | Unidad de medida, por ejemplo horas o minutos. |
| sensible | boolean | no | Si es sensible, sólo lo ven el tutor, la coordinación y el análisis con seudónimo. |
| fuente | varchar(16) | no | encuesta, control\\\_escolar, tutoria o sistema. |
| activo | boolean | no | Los inactivos dejan de exportarse. |
| creado\\\_en | timestamptz | no | Alta. |

**Reglas**

  - Semilla inicial: promedio\_bachillerato, puntaje\_examen\_admision, curso\_propedeutico\_acreditado, beca, adeudo\_reinscripcion, horas\_trabajo\_semana, minutos\_traslado, intencion\_reinscripcion y creditos\_complementarios (5 créditos que deben cumplirse en los primeros seis semestres, art. 70).

  

### **valores\_indicador**

Los valores de cada indicador por alumno, con su fecha de validez. Un valor nuevo nunca sobrescribe al anterior.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** administración (CSV), encuestas, tutoría

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (alumnos). |
| indicador\\\_id | integer | no | Indicador (indicadores). |
| valor\\\_numero | numeric | sí | Valor si el tipo es numero. |
| valor\\\_texto | varchar(200) | sí | Valor si el tipo es opcion o texto. |
| valor\\\_booleano | boolean | sí | Valor si el tipo es booleano. |
| vigente\\\_desde | date | no | Desde cuándo vale. |
| fuente\\\_detalle | varchar(120) | sí | Por ejemplo encuesta de seguimiento, semana 6. |
| registrado\\\_por | varchar(120) | no | Usuario, proceso o encuesta que lo registró. |
| registrado\\\_en | timestamptz | no | Cuándo lo supo el servidor. |

**Reglas**

  - Exactamente una columna valor\_\* con dato, validada contra el tipo y las opciones.
  - El valor vigente a una fecha es el más reciente con vigente\_desde menor o igual a ella.

  

### **encuestas**

Encuestas de ingreso, de seguimiento con nombre y de clima anónimas.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** coordinación de tutorías

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| clave | varchar(40) | no | Clave única. |
| titulo | varchar(160) | no | Título que ve el alumno. |
| tipo | varchar(12) | no | ingreso, seguimiento o clima. |
| anonima | boolean | no | Las de clima son anónimas; las de seguimiento llevan nombre. |
| explicacion | text | no | Para qué se usan las respuestas, quién las ve y que son voluntarias; se muestra antes de las preguntas. |

  

### **preguntas**

Preguntas versionadas. Cambiar la redacción crea una versión nueva, para no mezclar respuestas a textos distintos.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** coordinación de tutorías

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| encuesta\\\_id | integer | no | Encuesta (encuestas). |
| clave | varchar(60) | no | Clave estable de la pregunta entre versiones. |
| version | integer | no | Versión del texto. |
| texto | text | no | Lo que lee el alumno. |
| tipo\\\_respuesta | varchar(12) | no | escala\\\_1\\\_5, opcion, si\\\_no o rango. |
| opciones | jsonb | sí | Opciones o rangos válidos. |
| indicador\\\_id | integer | sí | Indicador que alimenta; sólo en encuestas con nombre. |
| orden | smallint | no | Posición en la encuesta. |
| activa | boolean | no | Sólo las activas se muestran. |

**Reglas**

  - Única por encuesta, clave y versión.
  - Toda pregunta ofrece prefiero no responder; ninguna es obligatoria.

  

### **aplicaciones\_encuesta**

Cada vez que se aplica una encuesta: cuándo abre, cuándo cierra y a quién va.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** coordinación de tutorías

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| encuesta\\\_id | integer | no | Encuesta (encuestas). |
| periodo\\\_id | integer | no | Periodo (periodos). |
| semana | smallint | sí | Semana del semestre, por ejemplo 6. |
| abre\\\_en | timestamptz | no | Apertura. |
| cierra\\\_en | timestamptz | no | Cierre; después no se aceptan respuestas. |
| alcance | jsonb | no | Grupos o carreras a los que va. |

  

### **codigos\_encuesta**

Códigos de un solo uso. En las encuestas con nombre se ligan al alumno; en las anónimas sólo al grupo.

**Llave:** codigo\_hash (varchar)    **Se envía a:** no se sincroniza    **La escriben:** el sistema al generar códigos

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| codigo\\\_hash | varchar(64) | no | SHA-256 del código; el código en claro sólo existe en el PDF impreso. |
| aplicacion\\\_id | integer | no | Aplicación (aplicaciones\\\_encuesta). |
| alumno\\\_id | bigint | sí | Sólo en encuestas con nombre. |
| grupo\\\_id | integer | sí | Sólo en encuestas anónimas. |
| usado | boolean | no | Si ya se usó. No guarda la hora de uso, para que no se pueda cruzar con otras tablas. |

  

### **respuestas**

Respuestas de las encuestas con nombre. Las ven sólo el tutor del alumno y la coordinación.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** el alumno, desde la página de encuestas

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| aplicacion\\\_id | integer | no | Aplicación (aplicaciones\\\_encuesta). |
| alumno\\\_id | bigint | no | Alumno (alumnos). |
| pregunta\\\_id | integer | no | Versión de la pregunta contestada (preguntas). |
| valor\\\_numero | numeric | sí | Respuesta numérica o de escala. |
| valor\\\_texto | varchar(200) | sí | Respuesta de opción. |
| no\\\_responde | boolean | no | true si eligió prefiero no responder. |
| respondida\\\_en | timestamptz | no | Cuándo contestó. |

**Reglas**

  - Si la pregunta alimenta un indicador, la respuesta también se registra en valores\_indicador.

  

### **respuestas\_anonimas**

Respuestas de las encuestas de clima. Están diseñadas para que no se pueda saber quién contestó.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** el alumno, desde la página de encuestas

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| aplicacion\\\_id | integer | no | Aplicación (aplicaciones\\\_encuesta). |
| envio\\\_id | uuid | no | Aleatorio; agrupa las respuestas de un mismo envío. |
| grupo\\\_id | integer | no | Grupo (grupos). |
| carrera\\\_id | integer | no | Carrera (carreras). |
| semestre | smallint | no | Semestre del grupo. |
| pregunta\\\_id | integer | no | Versión de la pregunta (preguntas). |
| valor\\\_numero | numeric | sí | Respuesta numérica o de escala. |
| valor\\\_texto | varchar(200) | sí | Respuesta de opción. |
| no\\\_responde | boolean | no | true si eligió prefiero no responder. |
| fecha | date | no | Sólo la fecha, sin hora. |

**Reglas**

  - No tiene columna de alumno ni de código.
  - Un grupo con menos de 5 envíos no se muestra ni se exporta; sólo cuenta en el total de su carrera.

  

## **L6 Tutorías**

El ciclo que cierra el diseño: una regla detecta una señal, se genera una alerta, el tutor actúa y semanas después registra cómo siguió el alumno. Con el tiempo esto dice qué acciones retienen alumnos.

### **asignaciones\_tutor**

Qué tutor acompaña a cada alumno y desde cuándo.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** coordinación de tutorías

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (alumnos). |
| tutor\\\_id | integer | no | Usuario con rol tutor (usuarios). |
| desde | date | no | Inicio de la asignación. |
| hasta | date | sí | Fin; vacío mientras siga vigente. |
| asignado\\\_por | integer | no | Usuario de coordinación (usuarios). |

**Reglas**

  - Un alumno tiene a lo más un tutor vigente.
  - Asignar un tutor a un grupo crea una fila por cada alumno vigente del grupo.

  

### **reglas\_alerta**

Reglas que detectan riesgo, con umbrales ajustables y versionados.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** coordinación de tutorías

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador de una versión concreta. |
| clave | varchar(40) | no | Clave estable de la regla. |
| version | integer | no | Cambiar un umbral crea una versión nueva. |
| descripcion | text | no | Qué detecta, en palabras simples. |
| prioridad | varchar(8) | no | baja, media, alta o critica. |
| parametros | jsonb | no | Umbrales, por ejemplo días seguidos con falta. |
| activa | boolean | no | Sólo las activas se evalúan. |
| creada\\\_por | integer | sí | Usuario (usuarios). |
| creada\\\_en | timestamptz | no | Alta de la versión. |

**Reglas**

  - Única por clave y versión.
  - Semilla: curso\_especial, unidades\_no\_alcanzadas, racha\_faltas\_escuela, asistencia\_clase\_baja, entregas\_faltantes, carga\_minima, ritmo\_egreso, intencion\_baja y sin\_actividad.

  

### **alertas**

Cada alumno en riesgo detectado por una regla, con las señales que lo explican.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** proceso nocturno; tutor al cerrar

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (alumnos). |
| regla\\\_id | integer | no | Versión de la regla que la disparó (reglas\\\_alerta). |
| regla\\\_clave | varchar(40) | no | Copia de la clave, para garantizar una alerta abierta por regla y alumno. |
| prioridad | varchar(8) | no | Prioridad de la regla al dispararse. |
| detectada\\\_en | timestamptz | no | Primera detección. |
| actualizada\\\_en | timestamptz | no | Última vez que se actualizaron las señales. |
| senales | jsonb | no | Valores que la dispararon, por ejemplo las fechas de las faltas. |
| estado | varchar(12) | no | nueva, en\\\_atencion o cerrada. |
| condicion\\\_resuelta | boolean | no | La condición ya no se cumple; la alerta sigue abierta hasta que una persona la cierra. |
| motivo\\\_cierre | varchar(20) | sí | atendida, falsa\\\_alarma, alumno\\\_dado\\\_de\\\_baja u otro. |
| cerrada\\\_por | integer | sí | Usuario que la cerró (usuarios). |
| cerrada\\\_en | timestamptz | sí | Cierre. |

**Reglas**

  - Índice único parcial por alumno\_id y regla\_clave mientras el estado no sea cerrada.
  - Sólo una persona la cierra, siempre con motivo.

  

### **intervenciones**

Lo que se hizo con un alumno y cómo siguió después.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** tutor

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| alumno\\\_id | bigint | no | Alumno (alumnos). |
| usuario\\\_id | integer | no | Quién la realizó (usuarios). |
| fecha | date | no | Cuándo se hizo. |
| tipo | varchar(20) | no | entrevista, asesoria\\\_academica, canalizacion, contacto\\\_ausente, reunion\\\_familia u otra. |
| acuerdos | text | sí | Qué se acordó. |
| fecha\\\_seguimiento | date | sí | Cuándo revisar cómo siguió. |
| resultado | varchar(16) | sí | mejoro, sin\\\_cambio, empeoro, no\\\_localizado, baja\\\_temporal o baja\\\_definitiva. |
| resultado\\\_registrado\\\_en | timestamptz | sí | Cuándo se registró el resultado. |
| registrado\\\_en | timestamptz | no | Alta. |

  

### **intervenciones\_alertas**

Qué alertas atiende cada intervención. Ligar una alerta la pasa a en\_atencion.

**Llave:** intervencion\_id + alerta\_id    **Se envía a:** no se sincroniza    **La escriben:** tutor

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| intervencion\\\_id | bigint | no | Intervención (intervenciones); parte de la llave. |
| alerta\\\_id | bigint | no | Alerta (alertas); parte de la llave. |

  

### **canalizaciones**

Envíos a otras áreas de la escuela y si respondieron.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** tutor; el área destino registra si atendió

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| intervencion\\\_id | bigint | no | Intervención de tipo canalizacion (intervenciones). |
| area | varchar(20) | no | psicologia, asesoria\\\_academica, becas, servicios\\\_escolares, salud u otra. |
| atendida | boolean | no | Si el área atendió al alumno. |
| atendida\\\_en | date | sí | Cuándo. |
| nota | text | sí | Comentario del área. |

**Reglas**

  - Aparece como pendiente para la coordinación si pasan 10 días hábiles sin atención.

  

## **L1 Seguridad y acceso**

Quién entra, con qué rol y qué puede ver de cada alumno, y el rastro de cada consulta. También los dispositivos autorizados, el historial de credenciales QR y la bitácora de lo que llega por sincronización.

### **usuarios**

Personas que entran a la API o al futuro panel: tutores, coordinación, profesores, analistas y administración.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| correo | varchar(160) | no | Correo único; se usa para iniciar sesión. |
| nombre | varchar(160) | no | Nombre para mostrar. |
| hash\\\_contrasena | varchar(200) | no | scrypt con sal y parámetros; la contraseña nunca se guarda en claro. |
| persona\\\_id | bigint | sí | Persona del padrón, por ejemplo el profesor (personas). |
| activo | boolean | no | Un usuario inactivo no puede iniciar sesión. |
| intentos\\\_fallidos | smallint | no | Fallos seguidos. |
| bloqueado\\\_hasta | timestamptz | sí | 5 fallos seguidos bloquean 15 minutos. |
| creado\\\_en | timestamptz | no | Alta. |

**Reglas**

  - Correo único.
  - El primer admin se crea con AQR\_TOKEN\_ADMIN.

  

### **usuarios\_roles**

Roles de cada usuario y, para coordinación, las carreras que cubre.

**Llave:** id (integer)    **Se envía a:** no se sincroniza    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | integer | no | Identificador. |
| usuario\\\_id | integer | no | Usuario (usuarios). |
| rol | varchar(24) | no | admin, coordinacion\\\_tutorias, tutor, profesor o analista. |
| carrera\\\_id | integer | sí | Alcance; obligatorio para coordinacion\\\_tutorias (carreras). |

**Reglas**

  - Única por usuario, rol y carrera.

  

### **sesiones\_usuario**

Sesiones abiertas. Como con los dispositivos, sólo se guarda el hash del token.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** inicio de sesión

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| usuario\\\_id | integer | no | Usuario (usuarios). |
| token\\\_hash | varchar(64) | no | SHA-256 del token opaco; único. |
| creada\\\_en | timestamptz | no | Inicio de sesión. |
| vence\\\_en | timestamptz | no | 12 horas después. |
| revocada\\\_en | timestamptz | sí | Cierre de sesión o revocación. |

  

### **accesos\_datos**

Quién consultó datos individuales sensibles de qué alumno, y cuándo. No se puede modificar desde la API.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** el servidor, en cada consulta

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| usuario\\\_id | integer | no | Quién consultó (usuarios). |
| alumno\\\_id | bigint | no | De quién (alumnos). |
| recurso | varchar(30) | no | alertas, intervenciones, indicadores\\\_sensibles o respuestas. |
| motivo | varchar(200) | sí | Obligatorio cuando consulta un admin. |
| accedido\\\_en | timestamptz | no | Cuándo. |

**Reglas**

  - Sólo inserción.

  

### **seudonimos**

La única unión entre una persona y su identificador en la capa analítica.

**Llave:** persona\_id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** el servidor, al dar de alta a la persona

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| persona\\\_id | bigint | no | Persona (personas); llave primaria. |
| seudonimo | uuid | no | Aleatorio y permanente; no se deriva de la matrícula ni del id. Único. |
| creado\\\_en | timestamptz | no | Alta. |

**Reglas**

  - El rol de base de datos aqr\_analista no puede leer esta tabla.

  

### **dispositivos**

Celulares de guardias y profesores, y PCs de profesores, autorizados a sincronizar. Cada uno tiene una persona responsable; los de puerta son los celulares personales de los guardias.

**Llave:** id (uuid)    **Se envía a:** no se sincroniza    **La escriben:** administración

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | uuid | no | Identificador. |
| nombre | varchar(80) | no | Nombre para reconocerlo. |
| tipo | varchar(10) | no | puerta (celular del guardia), profesor (celular o PC del profesor) o admin. |
| persona\\\_id | bigint | sí | Responsable (personas): el guardia en puerta, el profesor en profesor; obligatorio salvo en admin. |
| token\\\_hash | varchar(64) | no | SHA-256 del token; único. |
| desfase\\\_reloj\\\_ms | bigint | no | Último desfase medido de su reloj. |
| ultima\\\_sinc\\\_en | timestamptz | sí | Última sincronización. |
| revocado\\\_en | timestamptz | sí | Revocado: el servidor responde 401. |
| creado\\\_en | timestamptz | no | Alta. |

  

### **credenciales**

Historial de credenciales QR emitidas. La vigente es la de personas.version\_credencial.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** el servidor, al reponer

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| persona\\\_id | bigint | no | Persona (personas). |
| version | integer | no | Versión emitida. |
| emitida\\\_en | timestamptz | no | Emisión. |
| revocada\\\_en | timestamptz | sí | Revocación al reponer. |
| motivo\\\_revocacion | varchar(200) | sí | Por ejemplo extravío. |

**Reglas**

  - Única por persona y versión.

  

### **bitacora**

Cada versión recibida de sesiones, actividades, entregas y calificaciones por unidad, gane o no.

**Llave:** id (bigint)    **Se envía a:** no se sincroniza    **La escriben:** el servidor, en cada envío

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| id | bigint | no | Identificador. |
| tabla | varchar(40) | no | Tabla afectada. |
| registro\\\_id | varchar(64) | no | Registro afectado. |
| accion | varchar(12) | no | insertado, actualizado o descartado. |
| cambio | jsonb | no | La versión recibida completa. |
| dispositivo\\\_id | uuid | sí | Dispositivo de origen (dispositivos). |
| actor | varchar(120) | sí | Usuario, si no vino de un dispositivo. |
| creado\\\_en | timestamptz | no | Cuándo se registró. |

  

## **L5 Capa analítica**

Esquema analitica, sin nombres ni matrículas: cada alumno aparece sólo con su seudónimo. Se reconstruye completo cada noche en una transacción, así quien consulta durante el recalculo ve la versión anterior completa. Las alertas se evalúan sobre ella y se exporta a Parquet para minería de datos e IA.

### **dim\_fecha**

Una fila por fecha con su lugar en el calendario escolar.

**Llave:** fecha    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| fecha | date | no | Llave. |
| periodo\\\_id | integer | sí | Periodo de la fecha. |
| semana\\\_semestre | smallint | sí | Semana dentro del periodo; la 1 contiene la fecha de inicio. |
| dia\\\_semana | smallint | no | 1 lunes a 7 domingo. |
| tipo\\\_dia | varchar(12) | sí | Tipo según dias\\\_calendario. |
| asistencia\\\_obligatoria | boolean | no | true en días de clases y evaluación. |

  

### **dim\_alumno**

Atributos del alumno útiles para agrupar, sin identidad.

**Llave:** seudonimo    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Llave. |
| carrera | varchar(10) | no | Clave de la carrera. |
| plan | varchar(30) | no | Clave del plan. |
| cohorte | varchar(80) | no | Periodo de ingreso. |
| tipo\\\_ingreso | varchar(15) | no | Como en alumnos. |
| turno | varchar(40) | sí | Turno del grupo vigente. |

  

### **dim\_curso**

Atributos del curso y su materia.

**Llave:** curso\_id    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| curso\\\_id | integer | no | Llave. |
| materia\\\_clave | varchar(40) | no | Clave oficial. |
| creditos | smallint | no | Créditos SATCA. |
| unidades | smallint | no | Unidades de la materia. |
| semestre\\\_reticula | smallint | sí | Semestre sugerido en el plan. |
| carrera | varchar(10) | sí | Carrera del plan. |
| periodo\\\_id | integer | no | Periodo. |
| profesor\\\_seudonimo | uuid | no | Seudónimo del profesor. |

  

### **hechos\_asistencia\_escuela**

Asistencia diaria a la escuela de cada alumno activo, en cada día obligatorio.

**Llave:** seudonimo + fecha    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| fecha | date | no | Día (dim\\\_fecha). |
| grupo\\\_id | integer | no | Grupo vigente ese día. |
| estado | varchar(12) | no | presente, retardo, falta o justificada. |
| hora\\\_entrada\\\_local | time | sí | Primera entrada, en hora local. |
| minutos\\\_tarde | smallint | sí | Minutos después de la tolerancia del turno. |

**Reglas**

  - Un día sin ningún escaneo en toda la escuela se toma como falla del registro en la entrada y no genera faltas.

  

### **hechos\_clase\_programada**

Cada clase que debía darse según horario y calendario, y si se impartió.

**Llave:** curso\_id + fecha + hora\_inicio    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| curso\\\_id | integer | no | Curso (dim\\\_curso). |
| fecha | date | no | Día (dim\\\_fecha). |
| hora\\\_inicio | time | no | Del bloque de horario. |
| sesion\\\_id | uuid | sí | Sesión real del mismo curso y fecha; vacía si no se impartió. |
| impartida | boolean | no | false indica clase no impartida. |

  

### **hechos\_asistencia\_clase**

Estado vigente de cada alumno inscrito en cada clase impartida.

**Llave:** seudonimo + curso\_id + fecha    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| curso\\\_id | integer | no | Curso. |
| fecha | date | no | Día. |
| estado | varchar(12) | no | presente, retardo, falta, justificada o sin\\\_marca (cuenta como falta). |

  

### **hechos\_entregas**

Entregas con su retraso y calificación normalizada.

**Llave:** seudonimo + actividad\_id    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| actividad\\\_id | uuid | no | Actividad. |
| curso\\\_id | integer | no | Curso. |
| unidad | smallint | sí | Unidad de la actividad. |
| estado | varchar(12) | no | a\\\_tiempo, tarde o no\\\_entregada. |
| dias\\\_retraso | numeric | sí | Días después de la fecha límite. |
| calificacion\\\_pct | numeric | sí | Calificación entre puntaje máximo. |
| recibido\\\_en | timestamptz | no | Cuándo lo supo el servidor. |

  

### **hechos\_calificaciones\_unidad**

Calificaciones por unidad listas para agregar.

**Llave:** seudonimo + curso\_id + unidad + oportunidad    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| curso\\\_id | integer | no | Curso. |
| unidad | smallint | no | Unidad. |
| oportunidad | smallint | no | 1 o 2. |
| calificacion | smallint | no | 0 a 100. |
| alcanzada | boolean | no | calificacion mayor o igual a 70. |
| registrado\\\_en | timestamptz | no | Cuándo lo supo el servidor. |

  

### **hechos\_inscripciones**

Cada materia cursada con su tipo de curso y resultado.

**Llave:** seudonimo + curso\_id    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| curso\\\_id | integer | no | Curso (dim\\\_curso). |
| periodo\\\_id | integer | no | Periodo. |
| tipo\\\_curso | varchar(10) | no | ordinario, repeticion o especial. |
| modalidad | varchar(14) | no | presencial o semipresencial. |
| resultado | varchar(14) | no | en\\\_curso, acreditada, no\\\_acreditada o baja\\\_parcial. |
| calificacion\\\_final | smallint | sí | Vacía equivale a NA. |
| creditos | smallint | no | Créditos de la materia. |

  

### **hechos\_estatus**

Historial de estatus confirmado.

**Llave:** seudonimo + desde    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| estatus | varchar(16) | no | Como en estatus\\\_alumno. |
| desde | date | no | Inicio. |
| hasta | date | sí | Fin. |
| causa | varchar(30) | sí | Causa reglamentaria. |
| motivo | varchar(16) | sí | Motivo declarado. |

  

### **hechos\_alertas**

Alertas generadas, para medir volumen, tiempos de atención y falsas alarmas.

**Llave:** seudonimo + regla + detectada\_en    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| regla | varchar(40) | no | Clave de la regla. |
| version | integer | no | Versión de la regla. |
| prioridad | varchar(8) | no | Prioridad. |
| detectada\\\_en | timestamptz | no | Detección. |
| cerrada\\\_en | timestamptz | sí | Cierre. |
| motivo\\\_cierre | varchar(20) | sí | Motivo de cierre. |

  

### **hechos\_intervenciones**

Intervenciones y su resultado, para medir qué acciones retienen.

**Llave:** seudonimo + fecha + tipo    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| tipo | varchar(20) | no | Tipo de intervención. |
| fecha | date | no | Cuándo. |
| canalizada\\\_a | varchar(20) | sí | Área, si fue canalización. |
| resultado | varchar(16) | sí | Resultado del seguimiento. |

  

### **caracteristicas\_semanales**

Una fila por alumno activo y semana: lo que recibe un algoritmo. Cada valor usa sólo lo ocurrido y recibido hasta la fecha de corte, para que un modelo nunca aprenda con información del futuro.

**Llave:** seudonimo + periodo\_id + semana    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| periodo\\\_id | integer | no | Periodo. |
| semana | smallint | no | Semana del semestre. |
| fecha\\\_corte | date | no | Domingo de la semana. |
| version\\\_caracteristicas | varchar(10) | no | Versión del conjunto de características. |
| pct\\\_asistencia\\\_escuela | numeric(5,2) | sí | Días con entrada entre días obligatorios, en el periodo. |
| pct\\\_asistencia\\\_escuela\\\_2s | numeric(5,2) | sí | Lo mismo en las últimas 2 semanas. |
| pct\\\_asistencia\\\_clase | numeric(5,2) | sí | Clases impartidas con presente o retardo. |
| pct\\\_asistencia\\\_clase\\\_2s | numeric(5,2) | sí | Lo mismo en las últimas 2 semanas. |
| retardos | smallint | no | Entradas después de la tolerancia del turno. |
| racha\\\_max\\\_faltas | smallint | no | Mayor racha de días obligatorios con falta sin justificante. |
| racha\\\_actual\\\_faltas | smallint | no | Racha vigente al corte. |
| entregas\\\_a\\\_tiempo | smallint | no | Conteo. |
| entregas\\\_tarde | smallint | no | Conteo. |
| entregas\\\_no\\\_realizadas | smallint | no | Conteo. |
| promedio\\\_unidades | numeric(5,2) | sí | Promedio de calificaciones por unidad capturadas. |
| unidades\\\_no\\\_alcanzadas | smallint | no | Unidades bajo 70 en su mejor oportunidad. |
| creditos\\\_inscritos | smallint | no | Carga del periodo. |
| creditos\\\_acumulados | smallint | no | Créditos de materias acreditadas. |
| materias\\\_repeticion | smallint | no | Inscripciones en repetición. |
| materias\\\_especial | smallint | no | Inscripciones en curso especial. |
| semestres\\\_consumidos | smallint | no | Periodos semestrales desde el ingreso, contando los no reinscritos. |
| avance\\\_vs\\\_ritmo | numeric(6,2) | no | Créditos acumulados menos los esperados para terminar en el plazo máximo (12 o 16 semestres según la modalidad). |
| alertas\\\_abiertas | smallint | no | Al corte. |
| intervenciones\\\_recibidas | smallint | no | En el periodo. |

  

### **caracteristicas\_indicadores**

El valor vigente de cada indicador activo a cada fecha de corte. La exportación lo convierte en columnas.

**Llave:** seudonimo + fecha\_corte + indicador    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| fecha\\\_corte | date | no | Fecha de corte. |
| indicador | varchar(60) | no | Clave del indicador. |
| valor\\\_numero | numeric | sí | Valor numérico. |
| valor\\\_texto | varchar(200) | sí | Valor de opción o texto. |
| valor\\\_booleano | boolean | sí | Valor sí o no. |

  

### **etiquetas**

Qué pasó con el alumno en el periodo siguiente. Es lo que un modelo aprenderá a anticipar.

**Llave:** seudonimo + periodo\_id    **Se envía a:** no se sincroniza    **La escriben:** recalculo nocturno

|  |  |  |  |
| :-: | :-: | :-: | :-: |
| \*\*Columna\*\* | \*\*Tipo\*\* | \*\*Nulo\*\* | \*\*Descripción\*\* |
| seudonimo | uuid | no | Alumno. |
| periodo\\\_id | integer | no | Periodo semestral cursado. |
| etiqueta | varchar(16) | no | continua, baja\\\_temporal, baja\\\_definitiva, no\\\_reinscrito, egreso o pendiente. |
| causa | varchar(30) | sí | Causa, si fue baja definitiva. |
| periodo\\\_siguiente\\\_id | integer | sí | Periodo con el que se comparó. |

**Reglas**

  - Queda pendiente hasta que cierra la reinscripción del periodo siguiente; las pendientes no se usan para entrenar.

  

# **Quién ve qué**

El servidor aplicará estos permisos sobre los datos individuales de cada estudiante. Cada consulta a datos sensibles quedará en la bitácora de accesos, y ningún celular recibirá trayectoria, indicadores, encuestas ni tutorías.

|  |  |  |  |  |  |  |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| \*\*Dato individual\*\* | \*\*Guardia\*\* | \*\*Tutor\*\* | \*\*Coordinación\*\* | \*\*Profesor\*\* | \*\*Analista\*\* | \*\*Admin\*\* |
| Padrón y catálogos | datos mínimos | sí | sí | sí | sólo seudónimos | sí |
| Entradas a la escuela | las que registró | sus tutorados | su carrera | no | seudonimizado | sí |
| Asistencia, entregas y calificaciones | no | sus tutorados | su carrera | sus cursos | seudonimizado | sí |
| Indicadores sensibles | no | sus tutorados | su carrera | no | seudonimizado | con motivo |
| Respuestas de encuesta con nombre | no | sus tutorados | su carrera | nunca | seudonimizado | con motivo |
| Clima anónimo por grupo | no | 5 o más envíos | 5 o más envíos | no | 5 o más envíos | 5 o más envíos |
| Alertas e intervenciones | no | sus tutorados | su carrera | sólo si es su tutor | seudonimizado | con motivo |

# **Volumen de datos**

Las estimaciones de volumen quedan pendientes. No se encontró una fuente oficial y verificable con la matrícula actual del TESCHA por turno, y estimar sin ella daría cifras sin sustento. Cuando se obtengan los datos, se calcularán las filas por año de cada tabla y el tiempo del recalculo nocturno.

Datos necesarios, que puede proporcionar el Departamento de Control Escolar:

  - Matrícula por carrera, semestre y turno, al menos del turno vespertino.
  - Número de grupos y materias por grupo en cada semestre.
  - Horario de entrada de cada turno y la tolerancia que se aplica.
  - Calendario escolar oficial: días de clase, periodos de evaluación y vacaciones.
  - Número de accesos a la escuela y de guardias por turno.

# **Marco normativo y lineamientos**

Esta sección resume las normas que dan forma al diseño. No sustituye una revisión jurídica: lo relativo a datos personales debe validarse con la Unidad de Transparencia del TESCHA antes de capturar información real.

## **Manual de Lineamientos Académico-Administrativos del TecNM**

El capítulo 5, Lineamiento para el Proceso de Evaluación y Acreditación de Asignaturas (octubre de 2015), define cómo se evalúa y acredita una materia. La base lo modela así:

|  |  |  |
| :-: | :-: | :-: |
| \*\*Regla\*\* | \*\*Numeral\*\* | \*\*Dónde entra en la base\*\* |
| Escala de 0 a 100; se acredita con 70. | 5.4.2.12 | Calificación por unidad; una unidad se alcanza con 70 o más. |
| Se acredita sólo con el 100% de las competencias; la calificación final es el promedio. | 5.4.2.1, 5.4.3.4 | Resultado de la materia: promedio o NA. |
| Primera y segunda oportunidad en cada curso. | 5.4.2.2 | Calificaciones con oportunidad 1 y 2. |
| Curso ordinario, de repetición (empieza de cero) y especial (última vez). | 5.4.2.3 a 5.4.2.5 | Tipo de curso en cada inscripción. |
| No acreditar el curso especial causa baja definitiva. | 5.4.2.5, 5.4.6.7 | Regla de alerta de curso especial; baja propuesta y confirmada por una persona. |
| Repetición y especial no pueden ser semipresenciales. | 5.4.2.8 | Validación de la modalidad del curso. |
| Carga de 20 a 36 créditos; máximo 20 con curso especial. | 5.4.5.4, 5.4.5.15 | Regla de alerta de carga mínima. |
| De 7 a 12 periodos para egresar, contando los no reinscritos. | 5.4.5.3, 5.4.6.8 | Regla de ritmo de egreso y causa de plazo máximo agotado. |

## **Reglamento de Estudiantes del TESCHA**

El Reglamento de Estudiantes (marzo de 2024) retoma el manual del TecNM y agrega reglas propias que la base también aplica:

|  |  |  |
| :-: | :-: | :-: |
| \*\*Artículo\*\* | \*\*Qué establece\*\* | \*\*Cómo lo usa la base\*\* |
| 32 a 34 | La asignatura se acredita con el 100% de las competencias; primera y segunda oportunidad en cursos ordinario, de repetición y especial. | Calificaciones por unidad y tipo de curso. |
| 35 | Quien se ausentó sin justificación y no fue evaluado en primera oportunidad no tiene derecho a la segunda. | Hace de la asistencia una señal académica; candidata a una regla de alerta cuando se registren las fechas de evaluación de cada unidad. |
| 36 | El justificante oficial lo emite el Tecnológico y se presenta al tutor y a los docentes. | Tabla de justificantes; convierte faltas en justificadas. |
| 37 y 42 | La calificación final es entera; una fracción de 0.5 o más sube al entero siguiente. | Calificación final de la materia como número entero. |
| 44 | Se evalúa cada unidad; como máximo dos unidades por sesión, tres si la academia lo valida. | Una calificación por unidad y oportunidad. |
| 70 | Las actividades complementarias valen 5 créditos y deben cumplirse en los primeros seis semestres. | Indicador de créditos complementarios. |
| 124 a 126 | Baja parcial (10 días hábiles), temporal (20 días hábiles) y definitiva: curso especial no acreditado, 12 periodos en escolarizada o 16 en semipresencial, solicitud por motivos personales o indisciplina. | Historial de estatus con causa y motivo; modalidad del estudiante. |
| 142 | El estudiante debe asistir con puntualidad y portar su credencial, personal e intransferible, y exhibirla cuando se requiera. | Registro de entrada con credencial y medición de retardos. |

## **Protección de datos personales**

El TESCHA es un organismo público del Estado de México y, como tal, sujeto obligado de la Ley de Protección de Datos Personales en Posesión de Sujetos Obligados del Estado de México y Municipios, cuyo órgano garante es el Infoem. Para este sistema, eso implica, al menos:

  - Un aviso de privacidad que diga qué datos se tratan, para qué finalidades (control de asistencia, seguimiento tutorial e investigación con datos seudonimizados) y cuáles son sensibles.
  - Medidas de seguridad reforzadas para los datos sensibles, como adeudos, becas y respuestas de encuestas.
  - Atención a los derechos de acceso, rectificación, cancelación y oposición de los estudiantes.
  - Una política sobre el uso de celulares personales de los guardias para una función institucional.
  - Validar con la Unidad de Transparencia del TESCHA el texto vigente de la ley y el aviso de privacidad antes de capturar datos reales.

## **Tutoría**

El TecNM cuenta con un Lineamiento para la Operación del Programa de Tutoría, y sus institutos lo aplican mediante un Programa Institucional de Tutoría. El reglamento del TESCHA reconoce la tutoría como actividad complementaria (artículo 69). El módulo de tutorías de la base registra a los tutores, las alertas, las intervenciones y su resultado; sus categorías deberán ajustarse al programa vigente en el TESCHA.

## **Investigación**

El TecNM cuenta con un Lineamiento para la Operación de la Investigación Educativa (2015). Como el sistema será objeto de investigación, se recomienda:

  - Registrar el proyecto ante el área de investigación del TESCHA.
  - Obtener el consentimiento informado de los estudiantes para las encuestas; la página ya explica su propósito y permite no responder.
  - Analizar sólo datos seudonimizados y publicar resultados agregados, nunca casos individuales.
  - Revisar el diseño de las encuestas con el área de desarrollo académico o psicopedagogía.

## **Pendientes por confirmar con el TESCHA**

  - Horario de entrada de cada turno y tolerancia de retardo.
  - Calendario escolar oficial y fechas de cierre de reinscripción.
  - Matrícula por turno, para estimar el volumen de datos.
  - Programa Institucional de Tutoría vigente y quién asigna tutores.
  - Aviso de privacidad y política de uso de celulares personales.

# **Anexo A. Glosario**

## **Términos**

|  |  |
| :-: | :-: |
| \*\*Término\*\* | \*\*Significado\*\* |
| SATCA | Sistema de Asignación y Transferencia de Créditos Académicos. En cada materia aparece como tres números: horas de teoría, horas de práctica y créditos. |
| Unidad | Cada tema del programa de una materia; se evalúa como una competencia, en primera y segunda oportunidad. |
| Primera y segunda oportunidad | La evaluación de cada unidad durante el curso y la evaluación complementaria al final, para lo que quedó pendiente. |
| Curso ordinario, de repetición y especial | La primera, segunda y tercera vez que se cursa una materia. No acreditar el especial causa baja definitiva. |
| NA | Competencia no alcanzada: la materia no se acreditó. |
| Modalidad | Escolarizada o semipresencial; define el plazo máximo para egresar (12 o 16 periodos). |
| Baja parcial, temporal y definitiva | De algunas materias, de todo el semestre o del plan de estudios. |
| Retícula | El mapa de materias de un plan de estudios, con su semestre sugerido. |
| Credencial estática y dinámica | QR impreso que no cambia, o QR en el celular del estudiante que cambia cada pocos segundos. |
| Dispositivo de puerta | El celular personal de un guardia, registrado en el sistema para escanear entradas. |
| Sincronización | El envío de lo capturado en un celular al servidor y la recepción de los cambios del padrón. |
| Seudónimo | Identificador aleatorio que sustituye a la persona en la capa analítica. |
| Fecha de corte | El momento hasta el que se calculan las características de una semana, usando sólo lo que se sabía entonces. |
| Característica | Un dato por estudiante y semana que puede usar un algoritmo, como el porcentaje de asistencia. |
| Etiqueta de deserción | Lo que pasó con el estudiante en el periodo siguiente: continuó, se dio de baja o no se reinscribió. |
| Indicador | Un dato de contexto que se agrega sin cambiar la base, como la beca o las horas de trabajo. |
| Alerta, intervención y canalización | La señal de riesgo, lo que hizo el tutor y el envío a otra área de la escuela. |

## **Reglas de nombres**

  - Tablas, columnas, valores y campos en español.

<!-- end list -->

  - Sin acentos ni ñ en los identificadores (seccion, calificacion), para evitar problemas de codificación; los textos para personas sí llevan acentos.
  - Palabras unidas por guion bajo (hora\_corregida); tablas en plural (personas).
  - Una columna que se repite usa siempre el mismo nombre en todas las tablas (actualizado\_en, eliminado\_en).

# **Anexo B. Especificación del proyecto**

El proyecto se especifica por capacidades. Cada capacidad reúne requisitos con escenarios verificables, que después se convierten en pruebas. Este anexo resume de qué trata cada una; el detalle completo vive en la especificación del proyecto.

|  |  |
| :-: | :-: |
| \*\*Capacidad\*\* | \*\*De qué trata\*\* |
| Credenciales QR | Contenido firmado de la credencial, validación sin internet, reposición e impresión. |
| Padrón escolar | Personas, importación desde hojas de cálculo, cursos, inscripciones y horarios. |
| Autenticación de dispositivos | Alta y revocación de celulares y PCs, responsable de cada uno y qué puede hacer cada tipo. |
| Envío y recepción | Cómo llegan al servidor los registros capturados sin conexión y cómo reciben los dispositivos los cambios, sin duplicar ni perder datos. |
| Emparejamiento, sincronización y escaneo en el cliente | La aplicación móvil (y la de escritorio opcional del profesor): vinculación con el servidor, base local, envío con reintentos, lectura de credenciales y protección del celular del guardia. |
| Calendario y plan de estudios | Días de clase, turnos, carreras, planes, materias con SATCA y unidades, y retícula. |
| Trayectoria académica | Grupo, reinscripción, tipo de curso, calificación por unidad, resultado y estatus con causas de baja. |
| Asistencia esperada | Faltas reales a la escuela y a clase, y clases no impartidas. |
| Indicadores y encuestas | Datos de contexto ampliables y encuestas con nombre o anónimas. |
| Tutorías | Tutores, reglas de alerta, intervenciones, canalizaciones y resultado. |
| Usuarios y roles | Quién entra, con qué rol, qué ve y bitácora de accesos. |
| Capa analítica | Seudónimos, hechos, características a fecha de corte, etiquetas y exportación. |

Etapas planeadas después de la base: registro en la entrada, pase de lista, seguimiento de actividades, interfaz de tutorías, credencial dinámica y, cuando haya datos suficientes, el primer modelo de riesgo.

# **Referencias**

  - Tecnológico Nacional de México. Manual de Lineamientos Académico-Administrativos del TecNM, capítulo 5: Lineamiento para el Proceso de Evaluación y Acreditación de Asignaturas. Octubre de 2015.
  - Tecnológico de Estudios Superiores de Chalco. Reglamento de Estudiantes. Marzo de 2024.
  - Ley de Protección de Datos Personales en Posesión de Sujetos Obligados del Estado de México y Municipios. Órgano garante: Infoem.
  - Tecnológico Nacional de México. Lineamiento para la Operación del Programa de Tutoría y Lineamiento para la Operación de la Investigación Educativa.
  - Tecnológico Nacional de México. Programas de asignatura de Ingeniería en Sistemas Computacionales: clave, SATCA y temario de cada materia.
