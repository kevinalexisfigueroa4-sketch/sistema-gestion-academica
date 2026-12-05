# 5. Normalización (1FN, 2FN, 3FN), Decisiones de Diseño y Selección del SGBD

Este documento justifica la normalización aplicada al modelo relacional del **Sistema de Gestión Académica**, documenta las decisiones arquitectónicas tomadas durante el diseño y sustenta la elección de **PostgreSQL** como gestor de base de datos.

---

## 5.1 Análisis de Normalización

### Primera Forma Normal (1FN) — Atomicidad y eliminación de grupos repetitivos
**Criterio:** Cada columna debe contener valores atómicos (indivisibles), no deben existir grupos repetitivos ni listas dentro de una misma fila, y cada tabla debe tener una clave primaria definida.

**Cómo se aplica en nuestro diseño:**
- En el aplicativo en memoria, `Inscripcion` guarda una lista `__calificaciones: list[Calificacion]` y `Profesor` guarda una lista `__cursos_asignados: list[Curso]`.
- En el modelo relacional, **ninguna columna almacena listas ni cadenas separadas por comas**:
  - Las múltiples notas de una inscripción se extraen a la tabla independiente `calificaciones`, con una fila por cada calificación (`id_calificacion`, `id_inscripcion`, `nota`, `descripcion`, `fecha_registro`).
  - Los cursos asignados a un profesor se representan mediante la clave foránea `cursos.id_profesor`, eliminando cualquier atributo multivaluado en `profesores`.
- Todas las tablas definen una clave primaria explícita (`id_persona`, `id_modalidad`, `id_curso`, `id_inscripcion`, `id_calificacion`).

**Anomalías evitadas:** Impide problemas al insertar una cuarta o quinta nota, al modificar una nota individual sin reescribir una cadena completa o al calcular promedios con funciones de agregación SQL (`AVG`, `COUNT`).

---

### Segunda Forma Normal (2FN) — Eliminación de dependencias parciales
**Criterio:** Estar en 1FN y garantizar que todo atributo no clave dependa funcionalmente de la **clave primaria completa** (sin dependencias parciales respecto a una clave compuesta).

**Cómo se aplica en nuestro diseño:**
- La relación N:M entre aprendices y cursos se resuelve mediante la tabla `inscripciones`, cuya clave primaria subrogada es `id_inscripcion` (y clave candidata compuesta `(id_aprendiz, id_curso)`).
- Los atributos propios de `inscripciones` (`fecha_inscripcion`, `estado`) dependen completamente de la pareja `(id_aprendiz, id_curso)` —es decir, de la inscripción específica— y **no** únicamente del aprendiz ni únicamente del curso.
- Atributos como `nombre` del aprendiz o `duracion_horas` del curso **no** se replican en `inscripciones` ni en `calificaciones`, ya que dependerían solo de una parte de la relación.
- En el resto de tablas (`personas`, `profesores`, `aprendices`, `modalidades`, `cursos`, `calificaciones`), las claves primarias son simples (un solo atributo), por lo que cumplen 2FN por definición al no existir dependencias parciales posibles.

**Anomalías evitadas:**
- *Anomalía de actualización:* Cambiar el nombre o email de un aprendiz o la duración de un curso se realiza en un único registro, sin tener que actualizar múltiples inscripciones.
- *Anomalía de inserción:* Se pueden registrar aprendices y cursos de forma independiente antes de que exista cualquier inscripción.

---

### Tercera Forma Normal (3FN) — Eliminación de dependencias transitivas
**Criterio:** Estar en 2FN y garantizar que ningún atributo no clave dependa transitivamente de la clave primaria a través de otro atributo no clave.

**Cómo se aplica en nuestro diseño:**
1. **Separación de `modalidades` respecto a `cursos`:**  
   Si `cursos` almacenara `nombre_modalidad` y `descripcion_modalidad`, entonces `descripcion_modalidad` dependería de `nombre_modalidad` y no directamente de `id_curso` (dependencia transitiva). Al extraer la tabla catálogo `modalidades(id_modalidad, nombre, descripcion)` y referenciarla con `cursos.id_modalidad`, se elimina la redundancia y la dependencia transitiva.
2. **Separación de `personas` respecto a `profesores` y `aprendices`:**  
   Si `profesores` y `aprendices` duplicaran `documento`, `nombre` y `edad`, una misma persona que actúe como aprendiz en un curso complementario y profesor en otro tendría sus datos personales duplicados. Con la tabla supertipo `personas`, `nombre` y `edad` dependen únicamente de `id_persona`.
3. **Exclusión de atributos derivados (`promedio`, `aprobo`, `estado_academico`):**  
   El promedio y el estado académico (`Aprobado`, `Reprobado`, `Pendiente`) dependen de los valores de `calificaciones.nota` y de su cantidad, no de forma independiente de `id_inscripcion`. No almacenarlos como columnas evita que queden desactualizados al insertar o modificar una nota.
4. **Separación de datos del profesor respecto a `cursos`:**  
   En `cursos` solo se almacena `id_profesor`; los datos del docente (`profesion`, `especialidad`, `codigo`) residen únicamente en `profesores`.

**Anomalías evitadas:**
- *Anomalía de actualización:* Renombrar la descripción de una modalidad o actualizar la especialidad de un profesor afecta a una sola fila.
- *Anomalía de eliminación:* Eliminar todos los cursos de una modalidad no borra la definición de la modalidad en el sistema; eliminar una inscripción no borra al aprendiz ni al curso.

---

## 5.2 Decisiones clave de diseño

| Decisión | Alternativa descartada | Justificación |
|---|---|---|
| **Herencia por tabla por clase (*Class Table Inheritance*)**: `personas` + `profesores` + `aprendices` (1:1 por PK=FK) | Tabla única (`personas` con muchos campos `NULL`) o tablas concretas separadas sin supertipo | Mantiene integridad de `documento` único global, evita columnas nulas innecesarias y mapea directamente las clases `Persona`, `Profesor` y `Aprendiz` de Python. |
| **Claves primarias subrogadas (`INTEGER GENERATED ALWAYS AS IDENTITY`)** | Usar `documento` o `codigo` directamente como PK en todas las FK | Desacopla las relaciones internas de posibles correcciones en documentos o códigos institucionales, manteniendo `documento` y `codigo` como `UNIQUE`. |
| **Tipo `NUMERIC(3, 2)` para calificaciones** | `FLOAT` / `REAL` | Garantiza aritmética decimal exacta para notas (`0.00` a `5.00`) y promedios académicos sin errores de precisión binaria. |
| **`ON DELETE RESTRICT` en `inscripciones` y `modalidades`, `ON DELETE SET NULL` en `cursos.id_profesor`, `ON DELETE CASCADE` en `calificaciones`** | `CASCADE` global en todas las tablas | Protege el historial académico (no permite borrar un aprendiz o curso con inscripciones activas por accidente), permite desvincular un profesor sin borrar el curso y limpia automáticamente calificaciones huérfanas si se elimina una inscripción. |
| **Catálogo `modalidades` en BD** | `ENUM` fijo o texto libre en `cursos` | Refleja el principio **OCP** del código actual (`ModalidadCurso`): agregar nuevas modalidades (ej. *Virtual*, *Dual*) requiere solo un `INSERT`, sin migraciones DDL. |

---

## 5.3 Selección y justificación del SGBD: PostgreSQL

Para la implementación del sistema se selecciona **PostgreSQL** (versión 15 o superior) frente a alternativas como MySQL, MariaDB, SQLite y Microsoft SQL Server.

### Razones técnicas de la elección
1. **Rigor en integridad de datos y restricciones `CHECK`:** PostgreSQL hace cumplir estrictamente restricciones `CHECK` con expresiones regulares (`~`, `~*`), tipos `NUMERIC` exactos, claves foráneas y `GENERATED ALWAYS AS IDENTITY` conforme al estándar SQL. Esto permite trasladar fielmente las validaciones de dominio del aplicativo Python a la base de datos.
2. **Preparado para concurrencia y arquitectura API REST:** A diferencia de SQLite (orientado a almacenamiento embebido en archivo único con concurrencia de escritura limitada), PostgreSQL utiliza control de concurrencia multiversión (**MVCC**), ideal para atender múltiples peticiones simultáneas cuando se exponga la API REST en las siguientes fases.
3. **Excelente ecosistema con Python:** Cuenta con drivers maduros y de alto rendimiento (`psycopg` / `psycopg2`) que permiten implementar el patrón `Repositorio` directamente con SQL puro y consultas parametrizadas (previniendo inyección SQL), sin depender de frameworks ORM pesados.
4. **Software libre, multiplataforma y estándar de industria:** Sin costos de licenciamiento (a diferencia de Microsoft SQL Server en producción), disponible en Windows, Linux y contenedores Docker, y ampliamente soportado en entornos académicos y productivos.
5. **Capacidades avanzadas para informes académicos:** Soporte completo de vistas, CTEs (`WITH`), funciones de agregación y `FILTER` / `CASE` para calcular promedios, conteo de calificaciones y estado de aprobación directamente en consultas SQL limpias y eficientes.
