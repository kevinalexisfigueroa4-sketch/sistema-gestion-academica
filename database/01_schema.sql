-- ============================================================================
-- Sistema de Gestión Académica - Esquema Relacional (PostgreSQL 15+)
-- Fase 2: Implementación de tablas, claves, restricciones e índices
-- ============================================================================

-- 1. Tabla personas (supertipo)
CREATE TABLE IF NOT EXISTS personas (
    id_persona INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    documento VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(120) NOT NULL,
    edad SMALLINT NOT NULL,
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_personas_documento_numerico CHECK (documento ~ '^[0-9]+$'),
    CONSTRAINT chk_personas_nombre_len CHECK (char_length(trim(nombre)) >= 3),
    CONSTRAINT chk_personas_edad_rango CHECK (edad BETWEEN 0 AND 120)
);

-- 2. Tabla profesores (subtipo 1:0..1 de personas)
CREATE TABLE IF NOT EXISTS profesores (
    id_persona INTEGER PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    profesion VARCHAR(100) NOT NULL,
    especialidad VARCHAR(100) NOT NULL,
    CONSTRAINT fk_profesores_persona
        FOREIGN KEY (id_persona)
        REFERENCES personas (id_persona)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT chk_profesores_codigo_len CHECK (char_length(trim(codigo)) >= 3),
    CONSTRAINT chk_profesores_profesion_len CHECK (char_length(trim(profesion)) >= 3),
    CONSTRAINT chk_profesores_especialidad_len CHECK (char_length(trim(especialidad)) >= 3)
);

-- 3. Tabla aprendices (subtipo 1:0..1 de personas)
CREATE TABLE IF NOT EXISTS aprendices (
    id_persona INTEGER PRIMARY KEY,
    email VARCHAR(150) NOT NULL UNIQUE,
    telefono VARCHAR(20) NOT NULL,
    CONSTRAINT fk_aprendices_persona
        FOREIGN KEY (id_persona)
        REFERENCES personas (id_persona)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT chk_aprendices_email_formato CHECK (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
    CONSTRAINT chk_aprendices_telefono_numerico CHECK (telefono ~ '^[0-9]+$')
);

-- 4. Tabla modalidades (catálogo OCP)
CREATE TABLE IF NOT EXISTS modalidades (
    id_modalidad SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(150) NOT NULL,
    CONSTRAINT chk_modalidades_nombre CHECK (char_length(trim(nombre)) > 0),
    CONSTRAINT chk_modalidades_descripcion CHECK (char_length(trim(descripcion)) > 0)
);

-- Datos semilla iniciales de modalidades
INSERT INTO modalidades (nombre, descripcion)
VALUES
    ('Titulada', 'Formación Titulada'),
    ('Complementaria', 'Formación Complementaria')
ON CONFLICT (nombre) DO NOTHING;

-- 5. Tabla cursos
CREATE TABLE IF NOT EXISTS cursos (
    id_curso INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    nombre VARCHAR(120) NOT NULL,
    descripcion TEXT NOT NULL DEFAULT '',
    duracion_horas INTEGER NOT NULL,
    id_modalidad SMALLINT NOT NULL,
    id_profesor INTEGER NULL,
    CONSTRAINT fk_cursos_modalidad
        FOREIGN KEY (id_modalidad)
        REFERENCES modalidades (id_modalidad)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_cursos_profesor
        FOREIGN KEY (id_profesor)
        REFERENCES profesores (id_persona)
        ON DELETE SET NULL
        ON UPDATE CASCADE,
    CONSTRAINT chk_cursos_codigo CHECK (char_length(trim(codigo)) > 0),
    CONSTRAINT chk_cursos_nombre CHECK (char_length(trim(nombre)) > 0),
    CONSTRAINT chk_cursos_duracion CHECK (duracion_horas > 0)
);

-- 6. Tabla inscripciones (resuelve N:M entre aprendices y cursos)
CREATE TABLE IF NOT EXISTS inscripciones (
    id_inscripcion INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_aprendiz INTEGER NOT NULL,
    id_curso INTEGER NOT NULL,
    fecha_inscripcion DATE NOT NULL DEFAULT CURRENT_DATE,
    estado VARCHAR(20) NOT NULL DEFAULT 'Activa',
    CONSTRAINT fk_inscripciones_aprendiz
        FOREIGN KEY (id_aprendiz)
        REFERENCES aprendices (id_persona)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_inscripciones_curso
        FOREIGN KEY (id_curso)
        REFERENCES cursos (id_curso)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT uq_inscripciones_aprendiz_curso UNIQUE (id_aprendiz, id_curso),
    CONSTRAINT chk_inscripciones_estado CHECK (estado IN ('Activa', 'Finalizada', 'Cancelada', 'Retirada'))
);

-- 7. Tabla calificaciones (composición 1:N con inscripciones)
CREATE TABLE IF NOT EXISTS calificaciones (
    id_calificacion INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_inscripcion INTEGER NOT NULL,
    nota NUMERIC(3, 2) NOT NULL,
    descripcion VARCHAR(150) NOT NULL DEFAULT '',
    fecha_registro TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_calificaciones_inscripcion
        FOREIGN KEY (id_inscripcion)
        REFERENCES inscripciones (id_inscripcion)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT chk_calificaciones_nota_rango CHECK (nota >= 0.00 AND nota <= 5.00)
);

-- Índices recomendados para consultas frecuentes
CREATE INDEX IF NOT EXISTS idx_cursos_modalidad ON cursos (id_modalidad);
CREATE INDEX IF NOT EXISTS idx_cursos_profesor ON cursos (id_profesor);
CREATE INDEX IF NOT EXISTS idx_inscripciones_curso ON inscripciones (id_curso);
CREATE INDEX IF NOT EXISTS idx_calificaciones_inscripcion ON calificaciones (id_inscripcion);
