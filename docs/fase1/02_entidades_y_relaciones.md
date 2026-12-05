# 2. Entidades, Atributos y Relaciones del Dominio

A partir del análisis del aplicativo actual y de los requerimientos de la institución educativa, se definen las entidades del modelo conceptual, sus atributos principales, las reglas de negocio asociadas y las relaciones entre ellas.

---

## 2.1 Entidades identificadas

Se establecen **7 entidades principales** que representan fielmente los procesos académicos de formación titulada y complementaria:

1. **`Persona`**: Entidad supertipo que almacena los datos básicos y comunes de cualquier individuo vinculado a la institución (`documento`, `nombre`, `edad`). Evita la duplicación de datos personales y permite que una misma persona pueda, eventualmente, desempeñar más de un rol sin inconsistencias.
2. **`Profesor`**: Subtipo de `Persona` que almacena los atributos propios del docente (`codigo`, `profesion`, `especialidad`). Es el responsable académico de uno o varios cursos.
3. **`Aprendiz`**: Subtipo de `Persona` que almacena los datos de contacto del estudiante (`email`, `telefono`). Puede inscribirse en múltiples cursos.
4. **`Modalidad`**: Entidad catálogo que representa los tipos de formación ofrecidos por la institución (inicialmente *Titulada* y *Complementaria*). Refleja el principio **OCP** en la base de datos: nuevas modalidades pueden registrarse como filas sin alterar la estructura de la tabla `cursos`.
5. **`Curso`**: Entidad que representa cada programa o acción formativa ofertada (`codigo`, `nombre`, `descripcion`, `duracion_horas`), asociada a una `Modalidad` y opcionalmente a un `Profesor` responsable.
6. **`Inscripcion`**: Entidad asociativa que resuelve la relación **muchos a muchos (N:M)** entre `Aprendiz` y `Curso`. Registra la fecha de inscripción y el estado administrativo (`Activa`, `Finalizada`, `Cancelada`, `Retirada`), garantizando que un aprendiz no se inscriba dos veces al mismo curso.
7. **`Calificacion`**: Entidad dependiente de `Inscripcion` que almacena cada nota individual (`0.00` a `5.00`), una descripción opcional y la fecha de registro. Permite modificar, auditar e identificar de forma inequívoca cada calificación sin depender de índices en memoria.

---

## 2.2 Atributos principales por entidad

| Entidad | Clave Primaria (PK) | Claves Foráneas (FK) | Atributos propios |
|---|---|---|---|
| **Persona** | `id_persona` | — | `documento` (UQ), `nombre`, `edad`, `creado_en` |
| **Profesor** | `id_profesor` *(o PK=FK `id_persona`)* → se usa `id_persona` como PK y FK | `id_persona` → `personas(id_persona)` | `codigo` (UQ), `profesion`, `especialidad` |
| **Aprendiz** | `id_persona` (PK y FK) | `id_persona` → `personas(id_persona)` | `email` (UQ), `telefono` |
| **Modalidad** | `id_modalidad` | — | `nombre` (UQ), `descripcion` |
| **Curso** | `id_curso` | `id_modalidad` → `modalidades(id_modalidad)`, `id_profesor` → `profesores(id_persona)` (NULL) | `codigo` (UQ), `nombre`, `descripcion`, `duracion_horas` |
| **Inscripcion** | `id_inscripcion` | `id_aprendiz` → `aprendices(id_persona)`, `id_curso` → `cursos(id_curso)` | `fecha_inscripcion`, `estado` *(UQ compuesta: `id_aprendiz`, `id_curso`)* |
| **Calificacion** | `id_calificacion` | `id_inscripcion` → `inscripciones(id_inscripcion)` | `nota`, `descripcion`, `fecha_registro` |

> **Nota sobre rendimiento académico (promedio y aprobación):**  
> El promedio de notas, el conteo de calificaciones y el estado académico (`Pendiente`, `Aprobado`, `Reprobado`) son **atributos derivados** calculados a partir de las filas de `calificaciones` asociadas a una `inscripcion`. No se almacenan como columnas fijas para evitar anomalías de actualización y garantizar consistencia (reglas: mínimo `3` calificaciones y promedio `>= 3.0` para aprobar).

---

## 2.3 Relaciones y cardinalidades

| Relación | Tipo | Cardinalidad | Descripción y reglas de integridad |
|---|---|---|---|
| `Persona` — `Profesor` | Especialización / Herencia (1:1) | `1` a `0..1` | Una `Persona` puede ser a lo sumo un `Profesor`; todo `Profesor` corresponde obligatoriamente a una `Persona`. |
| `Persona` — `Aprendiz` | Especialización / Herencia (1:1) | `1` a `0..1` | Una `Persona` puede ser a lo sumo un `Aprendiz`; todo `Aprendiz` corresponde obligatoriamente a una `Persona`. |
| `Modalidad` — `Curso` | Asociación (1:N) | `1` a `0..N` | Una `Modalidad` clasifica a cero o muchos `Cursos`; cada `Curso` pertenece obligatoriamente a una sola `Modalidad`. |
| `Profesor` — `Curso` | Asociación (1:N) | `0..1` a `0..N` | Un `Profesor` puede ser responsable de cero o muchos `Cursos`; un `Curso` tiene como máximo un `Profesor` asignado (puede registrarse inicialmente sin profesor, `NULL`). |
| `Aprendiz` — `Curso` *(vía `Inscripcion`)* | Muchos a Muchos (N:M) | `N` a `M` | Un `Aprendiz` puede inscribirse en muchos `Cursos` y un `Curso` puede tener muchos `Aprendices`. Se resuelve mediante la entidad asociativa `Inscripcion`. |
| `Aprendiz` — `Inscripcion` | Asociación (1:N) | `1` a `0..N` | Un `Aprendiz` puede tener cero o muchas `Inscripciones`; cada `Inscripcion` pertenece a un único `Aprendiz`. |
| `Curso` — `Inscripcion` | Asociación (1:N) | `1` a `0..N` | Un `Curso` puede tener cero o muchas `Inscripciones`; cada `Inscripcion` corresponde a un único `Curso`. |
| `Inscripcion` — `Calificacion` | Composición (1:N) | `1` a `0..N` | Una `Inscripcion` puede acumular cero o muchas `Calificaciones`; cada `Calificacion` pertenece obligatoriamente a una única `Inscripcion` (si se elimina la inscripción, se eliminan en cascada sus calificaciones). |

---

## 2.4 Reglas de negocio trasladadas al diseño de datos

1. **Identificación única de personas:** El `documento` debe contener solo dígitos y ser único en el sistema.
2. **Validación de datos personales:** El `nombre` debe tener mínimo 3 caracteres; la `edad` debe estar entre `0` y `120`.
3. **Unicidad de códigos y contacto:** El `codigo` del profesor, el `codigo` del curso, el `nombre` de la modalidad y el `email` del aprendiz deben ser únicos.
4. **Duración válida de cursos:** `duracion_horas` debe ser estrictamente mayor que `0`.
5. **No duplicidad de inscripciones:** Un aprendiz no puede inscribirse más de una vez al mismo curso (`UNIQUE (id_aprendiz, id_curso)`).
6. **Estados válidos de inscripción:** Solo se admiten estados controlados (`Activa`, `Finalizada`, `Cancelada`, `Retirada`), con valor por defecto `Activa`.
7. **Rango de calificaciones:** Toda `nota` debe encontrarse en el intervalo `[0.00, 5.00]` con precisión de dos decimales.
8. **Regla de aprobación (capa de dominio/consultas):** Un aprendiz aprueba un curso cuando posee al menos `3` calificaciones registradas en su inscripción y su promedio es mayor o igual a `3.00`.
