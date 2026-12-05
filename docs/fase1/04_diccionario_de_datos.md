# 4. Diccionario de Datos (PostgreSQL)

Este documento detalla la estructura completa de cada tabla del **Sistema de Gestión Académica** para su implementación en **PostgreSQL**, especificando por cada columna: nombre, descripción, tipo de dato, tamaño/precisión, nulabilidad, restricciones y tipo de clave.

---

## 4.1 Tabla `personas`
Almacena la información común de todas las personas registradas en la institución (supertipo de `profesores` y `aprendices`).

| Nombre | Descripción | Tipo de dato | Tamaño / Precisión | Nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id_persona` | Identificador único interno de la persona. | `INTEGER` | 4 bytes | NO | `GENERATED ALWAYS AS IDENTITY` | **PK** |
| `documento` | Número de documento de identidad (solo dígitos). | `VARCHAR` | 20 | NO | `UNIQUE`, `CHECK (documento ~ '^[0-9]+$')` | UK |
| `nombre` | Nombre completo de la persona. | `VARCHAR` | 120 | NO | `CHECK (char_length(trim(nombre)) >= 3)` | — |
| `edad` | Edad de la persona en años. | `SMALLINT` | 2 bytes | NO | `CHECK (edad BETWEEN 0 AND 120)` | — |
| `creado_en` | Fecha y hora de creación del registro. | `TIMESTAMP` | — | NO | `DEFAULT CURRENT_TIMESTAMP` | — |

---

## 4.2 Tabla `profesores`
Subtipo de `personas` que almacena los datos laborales y académicos propios de los instructores/profesores.

| Nombre | Descripción | Tipo de dato | Tamaño / Precisión | Nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id_persona` | Referencia a la persona correspondiente al profesor. | `INTEGER` | 4 bytes | NO | `REFERENCES personas(id_persona) ON DELETE CASCADE ON UPDATE CASCADE` | **PK / FK** |
| `codigo` | Código institucional único del profesor. | `VARCHAR` | 30 | NO | `UNIQUE`, `CHECK (char_length(trim(codigo)) >= 3)` | UK |
| `profesion` | Título o profesión del docente. | `VARCHAR` | 100 | NO | `CHECK (char_length(trim(profesion)) >= 3)` | — |
| `especialidad` | Área de especialidad académica del docente. | `VARCHAR` | 100 | NO | `CHECK (char_length(trim(especialidad)) >= 3)` | — |

---

## 4.3 Tabla `aprendices`
Subtipo de `personas` que almacena los datos de contacto propios de los aprendices.

| Nombre | Descripción | Tipo de dato | Tamaño / Precisión | Nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id_persona` | Referencia a la persona correspondiente al aprendiz. | `INTEGER` | 4 bytes | NO | `REFERENCES personas(id_persona) ON DELETE CASCADE ON UPDATE CASCADE` | **PK / FK** |
| `email` | Correo electrónico institucional o personal del aprendiz. | `VARCHAR` | 150 | NO | `UNIQUE`, `CHECK (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$')` | UK |
| `telefono` | Número telefónico de contacto (solo dígitos). | `VARCHAR` | 20 | NO | `CHECK (telefono ~ '^[0-9]+$')` | — |

---

## 4.4 Tabla `modalidades`
Catálogo de modalidades de formación ofrecidas por la institución (Titulada, Complementaria y futuras extensiones).

| Nombre | Descripción | Tipo de dato | Tamaño / Precisión | Nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id_modalidad` | Identificador único de la modalidad. | `SMALLINT` | 2 bytes | NO | `GENERATED ALWAYS AS IDENTITY` | **PK** |
| `nombre` | Nombre corto de la modalidad (ej. `Titulada`, `Complementaria`). | `VARCHAR` | 50 | NO | `UNIQUE`, `CHECK (char_length(trim(nombre)) > 0)` | UK |
| `descripcion` | Descripción completa de la modalidad (ej. `Formación Titulada`). | `VARCHAR` | 150 | NO | `CHECK (char_length(trim(descripcion)) > 0)` | — |

---

## 4.5 Tabla `cursos`
Registra los cursos ofertados por la institución, su modalidad de formación y el profesor responsable asignado.

| Nombre | Descripción | Tipo de dato | Tamaño / Precisión | Nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id_curso` | Identificador único interno del curso. | `INTEGER` | 4 bytes | NO | `GENERATED ALWAYS AS IDENTITY` | **PK** |
| `codigo` | Código único identificador del curso. | `VARCHAR` | 30 | NO | `UNIQUE`, `CHECK (char_length(trim(codigo)) > 0)` | UK |
| `nombre` | Nombre del curso. | `VARCHAR` | 120 | NO | `CHECK (char_length(trim(nombre)) > 0)` | — |
| `descripcion` | Descripción detallada de los objetivos y contenido del curso. | `TEXT` | Variable | NO | `DEFAULT ''` | — |
| `duracion_horas` | Intensidad horaria total del curso en horas. | `INTEGER` | 4 bytes | NO | `CHECK (duracion_horas > 0)` | — |
| `id_modalidad` | Modalidad a la que pertenece el curso. | `SMALLINT` | 2 bytes | NO | `REFERENCES modalidades(id_modalidad) ON DELETE RESTRICT ON UPDATE CASCADE` | **FK** |
| `id_profesor` | Profesor responsable del curso (puede crearse sin asignar). | `INTEGER` | 4 bytes | SÍ | `REFERENCES profesores(id_persona) ON DELETE SET NULL ON UPDATE CASCADE` | **FK** |

---

## 4.6 Tabla `inscripciones`
Entidad asociativa que resuelve la relación N:M entre `aprendices` y `cursos`, controlando la fecha y el estado de la inscripción.

| Nombre | Descripción | Tipo de dato | Tamaño / Precisión | Nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id_inscripcion` | Identificador único de la inscripción. | `INTEGER` | 4 bytes | NO | `GENERATED ALWAYS AS IDENTITY` | **PK** |
| `id_aprendiz` | Aprendiz inscrito en el curso. | `INTEGER` | 4 bytes | NO | `REFERENCES aprendices(id_persona) ON DELETE RESTRICT ON UPDATE CASCADE`; parte de `UNIQUE (id_aprendiz, id_curso)` | **FK** |
| `id_curso` | Curso en el que se inscribe el aprendiz. | `INTEGER` | 4 bytes | NO | `REFERENCES cursos(id_curso) ON DELETE RESTRICT ON UPDATE CASCADE`; parte de `UNIQUE (id_aprendiz, id_curso)` | **FK** |
| `fecha_inscripcion` | Fecha en la que se formaliza la inscripción. | `DATE` | 4 bytes | NO | `DEFAULT CURRENT_DATE` | — |
| `estado` | Estado administrativo actual de la inscripción. | `VARCHAR` | 20 | NO | `DEFAULT 'Activa'`, `CHECK (estado IN ('Activa', 'Finalizada', 'Cancelada', 'Retirada'))` | — |

---

## 4.7 Tabla `calificaciones`
Almacena cada nota individual registrada para una inscripción específica, permitiendo auditoría y cálculo exacto del rendimiento académico.

| Nombre | Descripción | Tipo de dato | Tamaño / Precisión | Nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id_calificacion` | Identificador único de la calificación. | `INTEGER` | 4 bytes | NO | `GENERATED ALWAYS AS IDENTITY` | **PK** |
| `id_inscripcion` | Inscripción a la que pertenece la calificación. | `INTEGER` | 4 bytes | NO | `REFERENCES inscripciones(id_inscripcion) ON DELETE CASCADE ON UPDATE CASCADE` | **FK** |
| `nota` | Valor numérico de la calificación en escala de `0.00` a `5.00`. | `NUMERIC` | `(3, 2)` | NO | `CHECK (nota >= 0.00 AND nota <= 5.00)` | — |
| `descripcion` | Concepto o actividad evaluada (ej. Taller 1, Examen final). | `VARCHAR` | 150 | NO | `DEFAULT ''` | — |
| `fecha_registro` | Fecha y hora de registro de la calificación. | `TIMESTAMP` | — | NO | `DEFAULT CURRENT_TIMESTAMP` | — |

---

## 4.8 Resumen de convenciones de tipos en PostgreSQL

- **Claves primarias:** Se utilizan claves subrogadas `INTEGER` / `SMALLINT` con `GENERATED ALWAYS AS IDENTITY` (estándar SQL moderno en PostgreSQL frente a `SERIAL`), evitando propagar cambios en datos de negocio (`documento`, `codigo`) a las claves foráneas.
- **Notas académicas:** Se usa `NUMERIC(3, 2)` en lugar de `FLOAT`/`DOUBLE PRECISION` para evitar errores de redondeo en punto flotante al promediar calificaciones.
- **Cadenas con validación:** Se combinan `VARCHAR(n)` con expresiones regulares (`~`, `~*`) y `char_length(trim(...))` para reflejar en la base de datos las mismas reglas que hoy existen en las clases de dominio de Python.
