-- ============================================================================
-- Sistema de Gestión Académica - Pruebas CRUD y Consultas Académicas
-- Ejecutar después de database/01_schema.sql
-- ============================================================================

-- 1. INSERTAR: Profesor
WITH nueva_persona AS (
    INSERT INTO personas (documento, nombre, edad)
    VALUES ('1001234567', 'Carlos Andrés Mejía', 38)
    RETURNING id_persona
)
INSERT INTO profesores (id_persona, codigo, profesion, especialidad)
SELECT id_persona, 'PROF-001', 'Ingeniero de Sistemas', 'Bases de Datos'
FROM nueva_persona;

-- 2. INSERTAR: Aprendiz
WITH nueva_persona AS (
    INSERT INTO personas (documento, nombre, edad)
    VALUES ('1075797041', 'Laura Sofía Gómez', 21)
    RETURNING id_persona
)
INSERT INTO aprendices (id_persona, email, telefono)
SELECT id_persona, 'laura.gomez@correo.edu.co', '3104567890'
FROM nueva_persona;

-- 3. INSERTAR: Curso con modalidad Titulada y profesor asignado
INSERT INTO cursos (codigo, nombre, descripcion, duracion_horas, id_modalidad, id_profesor)
VALUES (
    'ADSO-101',
    'Análisis y Desarrollo de Software',
    'Formación integral en desarrollo backend y bases de datos relacionales.',
    2200,
    (SELECT id_modalidad FROM modalidades WHERE nombre = 'Titulada'),
    (SELECT id_persona FROM profesores WHERE codigo = 'PROF-001')
);

-- 4. INSERTAR: Inscripción del aprendiz en el curso
INSERT INTO inscripciones (id_aprendiz, id_curso)
VALUES (
    (SELECT p.id_persona FROM personas p INNER JOIN aprendices a ON a.id_persona = p.id_persona WHERE p.documento = '1075797041'),
    (SELECT id_curso FROM cursos WHERE codigo = 'ADSO-101')
);

-- 5. INSERTAR: Calificaciones (3 notas para evaluar aprobación)
INSERT INTO calificaciones (id_inscripcion, nota, descripcion)
VALUES
    ((SELECT id_inscripcion FROM inscripciones LIMIT 1), 4.20, 'Taller de Modelado ER'),
    ((SELECT id_inscripcion FROM inscripciones LIMIT 1), 3.80, 'Parcial de Normalización'),
    ((SELECT id_inscripcion FROM inscripciones LIMIT 1), 4.50, 'Proyecto SQL PostgreSQL');

-- 6. CONSULTAR: Rendimiento académico (promedio, conteo y estado de aprobación)
SELECT
    p.documento,
    p.nombre AS aprendiz,
    c.codigo AS codigo_curso,
    c.nombre AS curso,
    m.nombre AS modalidad,
    i.estado AS estado_inscripcion,
    COUNT(cal.id_calificacion) AS total_notas,
    COALESCE(ROUND(AVG(cal.nota), 2), 0.00) AS promedio,
    CASE
        WHEN COUNT(cal.id_calificacion) < 3 THEN 'Pendiente (mínimo 3 notas)'
        WHEN AVG(cal.nota) >= 3.00 THEN 'Aprobado'
        ELSE 'Reprobado'
    END AS estado_academico
FROM inscripciones i
INNER JOIN aprendices a ON a.id_persona = i.id_aprendiz
INNER JOIN personas p ON p.id_persona = a.id_persona
INNER JOIN cursos c ON c.id_curso = i.id_curso
INNER JOIN modalidades m ON m.id_modalidad = c.id_modalidad
LEFT JOIN calificaciones cal ON cal.id_inscripcion = i.id_inscripcion
GROUP BY p.documento, p.nombre, c.codigo, c.nombre, m.nombre, i.estado;

-- 7. ACTUALIZAR: Modificar una calificación y estado de inscripción
UPDATE calificaciones
SET nota = 4.60
WHERE descripcion = 'Parcial de Normalización';

UPDATE inscripciones
SET estado = 'Finalizada'
WHERE id_inscripcion = (SELECT id_inscripcion FROM inscripciones LIMIT 1);

-- 8. ELIMINAR: Borrar una calificación de prueba (las inscripciones protegen borrado de aprendices/cursos)
DELETE FROM calificaciones
WHERE descripcion = 'Taller de Modelado ER';
