# 3. Modelo Entidad-Relación (MER) y Modelo Relacional

Este documento presenta el **Modelo Entidad-Relación (MER)** del Sistema de Gestión Académica y su transformación al **Modelo Relacional** orientado a **PostgreSQL**.

---

## 3.1 Diagrama Entidad-Relación (MER)

El siguiente diagrama representa las entidades, sus atributos, claves primarias (`PK`), claves foráneas (`FK`), claves únicas (`UK`), relaciones y cardinalidades:

```mermaid
erDiagram
    PERSONAS {
        INT id_persona PK
        VARCHAR documento UK
        VARCHAR nombre
        SMALLINT edad
        TIMESTAMP creado_en
    }

    PROFESORES {
        INT id_persona PK, FK
        VARCHAR codigo UK
        VARCHAR profesion
        VARCHAR especialidad
    }

    APRENDICES {
        INT id_persona PK, FK
        VARCHAR email UK
        VARCHAR telefono
    }

    MODALIDADES {
        SMALLINT id_modalidad PK
        VARCHAR nombre UK
        VARCHAR descripcion
    }

    CURSOS {
        INT id_curso PK
        VARCHAR codigo UK
        VARCHAR nombre
        TEXT descripcion
        INT duracion_horas
        SMALLINT id_modalidad FK
        INT id_profesor FK
    }

    INSCRIPCIONES {
        INT id_inscripcion PK
        INT id_aprendiz FK
        INT id_curso FK
        DATE fecha_inscripcion
        VARCHAR estado
    }

    CALIFICACIONES {
        INT id_calificacion PK
        INT id_inscripcion FK
        NUMERIC nota
        VARCHAR descripcion
        TIMESTAMP fecha_registro
    }

    PERSONAS ||--o| PROFESORES : "es_un (1:0..1)"
    PERSONAS ||--o| APRENDICES : "es_un (1:0..1)"
    MODALIDADES ||--o{ CURSOS : "clasifica (1:0..N)"
    PROFESORES |o--o{ CURSOS : "imparte (0..1:0..N)"
    APRENDICES ||--o{ INSCRIPCIONES : "realiza (1:0..N)"
    CURSOS ||--o{ INSCRIPCIONES : "recibe (1:0..N)"
    INSCRIPCIONES ||--o{ CALIFICACIONES : "registra (1:0..N)"
```

---

## 3.2 Conversión al Modelo Relacional

### Notación relacional

- **personas** (<u>`id_persona`</u>, `documento` [UQ], `nombre`, `edad`, `creado_en`)
- **profesores** (<u>`id_persona`</u> [FK → `personas.id_persona`], `codigo` [UQ], `profesion`, `especialidad`)
- **aprendices** (<u>`id_persona`</u> [FK → `personas.id_persona`], `email` [UQ], `telefono`)
- **modalidades** (<u>`id_modalidad`</u>, `nombre` [UQ], `descripcion`)
- **cursos** (<u>`id_curso`</u>, `codigo` [UQ], `nombre`, `descripcion`, `duracion_horas`, `id_modalidad` [FK → `modalidades.id_modalidad`], `id_profesor` [FK → `profesores.id_persona`, NULL])
- **inscripciones** (<u>`id_inscripcion`</u>, `id_aprendiz` [FK → `aprendices.id_persona`], `id_curso` [FK → `cursos.id_curso`], `fecha_inscripcion`, `estado`) — *Restricción única compuesta:* `UNIQUE (id_aprendiz, id_curso)`
- **calificaciones** (<u>`id_calificacion`</u>, `id_inscripcion` [FK → `inscripciones.id_inscripcion`], `nota`, `descripcion`, `fecha_registro`)

---

## 3.3 Restricciones de integridad y comportamiento referencial (PostgreSQL)

### 1. Tabla `personas`
- **PK:** `id_persona` (`GENERATED ALWAYS AS IDENTITY`)
- **UNIQUE:** `documento`
- **CHECK:**
  - `char_length(trim(nombre)) >= 3`
  - `documento ~ '^[0-9]+$'` (solo dígitos, acorde a `Persona.set_documento()`)
  - `edad BETWEEN 0 AND 120`

### 2. Tabla `profesores`
- **PK y FK:** `id_persona` referencia `personas(id_persona)` con `ON DELETE CASCADE ON UPDATE CASCADE`
- **UNIQUE:** `codigo`
- **CHECK:**
  - `char_length(trim(codigo)) >= 3`
  - `char_length(trim(profesion)) >= 3`
  - `char_length(trim(especialidad)) >= 3`

### 3. Tabla `aprendices`
- **PK y FK:** `id_persona` referencia `personas(id_persona)` con `ON DELETE CASCADE ON UPDATE CASCADE`
- **UNIQUE:** `email`
- **CHECK:**
  - `email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'`
  - `telefono ~ '^[0-9]+$'`

### 4. Tabla `modalidades`
- **PK:** `id_modalidad` (`GENERATED ALWAYS AS IDENTITY`)
- **UNIQUE:** `nombre`
- **Datos semilla iniciales:** `('Titulada', 'Formación Titulada')`, `('Complementaria', 'Formación Complementaria')`

### 5. Tabla `cursos`
- **PK:** `id_curso` (`GENERATED ALWAYS AS IDENTITY`)
- **UNIQUE:** `codigo`
- **FK:**
  - `id_modalidad` referencia `modalidades(id_modalidad)` con `ON DELETE RESTRICT ON UPDATE CASCADE`
  - `id_profesor` referencia `profesores(id_persona)` con `ON DELETE SET NULL ON UPDATE CASCADE` (permite desvincular un profesor sin perder el historial del curso)
- **CHECK:**
  - `char_length(trim(codigo)) > 0`
  - `char_length(trim(nombre)) > 0`
  - `duracion_horas > 0`

### 6. Tabla `inscripciones`
- **PK:** `id_inscripcion` (`GENERATED ALWAYS AS IDENTITY`)
- **FK:**
  - `id_aprendiz` referencia `aprendices(id_persona)` con `ON DELETE RESTRICT ON UPDATE CASCADE`
  - `id_curso` referencia `cursos(id_curso)` con `ON DELETE RESTRICT ON UPDATE CASCADE`
- **UNIQUE:** `(id_aprendiz, id_curso)` — impide que un aprendiz se inscriba dos veces al mismo curso.
- **CHECK:**
  - `estado IN ('Activa', 'Finalizada', 'Cancelada', 'Retirada')`
- **DEFAULT:** `fecha_inscripcion DEFAULT CURRENT_DATE`, `estado DEFAULT 'Activa'`

### 7. Tabla `calificaciones`
- **PK:** `id_calificacion` (`GENERATED ALWAYS AS IDENTITY`)
- **FK:**
  - `id_inscripcion` referencia `inscripciones(id_inscripcion)` con `ON DELETE CASCADE ON UPDATE CASCADE`
- **CHECK:**
  - `nota >= 0.00 AND nota <= 5.00`
- **DEFAULT:** `descripcion DEFAULT ''`, `fecha_registro DEFAULT CURRENT_TIMESTAMP`

---

## 3.4 Índices recomendados para consultas frecuentes

| Tabla | Índice | Propósito |
|---|---|---|
| `cursos` | `idx_cursos_modalidad (id_modalidad)` | Filtrar cursos por modalidad titulada o complementaria. |
| `cursos` | `idx_cursos_profesor (id_profesor)` | Consultar los cursos asignados a un profesor. |
| `inscripciones` | `idx_inscripciones_curso (id_curso)` | Listar aprendices inscritos en un curso e informes por curso. |
| `calificaciones` | `idx_calificaciones_inscripcion (id_inscripcion)` | Calcular promedios, contar notas y generar informes académicos. |

*(Las columnas `UNIQUE` —`personas.documento`, `profesores.codigo`, `aprendices.email`, `cursos.codigo` y `(inscripciones.id_aprendiz, inscripciones.id_curso)`— crean índices B-Tree automáticamente en PostgreSQL).*
