from typing import List, Optional
from app.infraestructura.conexion_pg import ConexionPostgreSQL
from app.interfaces.repositorio import Repositorio
from app.modelos.aprendiz import Aprendiz
from app.modelos.calificacion import Calificacion
from app.modelos.curso import Curso, FormacionComplementaria, FormacionTitulada
from app.modelos.inscripcion import Inscripcion


def _crear_modalidad(nombre: str):
    if nombre.strip().lower() == "titulada":
        return FormacionTitulada()
    return FormacionComplementaria()


class RepositorioInscripcionesPG(Repositorio[Inscripcion]):
    """Implementación PostgreSQL del repositorio de inscripciones y calificaciones."""

    def __init__(self, conexion: ConexionPostgreSQL):
        self.__conexion = conexion

    def _separar_clave(self, id_entidad: str):
        partes = id_entidad.split("-", 1)
        if len(partes) != 2:
            return None, None
        return partes[0].strip(), partes[1].strip()

    def guardar(self, entidad: Inscripcion) -> None:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO inscripciones (id_aprendiz, id_curso, fecha_inscripcion, estado)
                    VALUES (
                        (SELECT a.id_persona
                         FROM aprendices a
                         INNER JOIN personas p ON p.id_persona = a.id_persona
                         WHERE p.documento = %s),
                        (SELECT id_curso FROM cursos WHERE codigo = %s),
                        %s,
                        %s
                    )
                    """,
                    (
                        entidad.get_aprendiz().get_documento(),
                        entidad.get_curso().get_codigo(),
                        entidad.get_fecha(),
                        entidad.get_estado(),
                    ),
                )
            conn.commit()

    def _cargar_calificaciones(self, cur, id_inscripcion: int, inscripcion: Inscripcion) -> None:
        cur.execute(
            """
            SELECT nota, descripcion
            FROM calificaciones
            WHERE id_inscripcion = %s
            ORDER BY id_calificacion ASC
            """,
            (id_inscripcion,),
        )
        for nota, descripcion in cur.fetchall():
            inscripcion.agregar_calificacion(Calificacion(float(nota), descripcion or ""))

    def _construir_inscripcion(self, cur, fila) -> Inscripcion:
        (
            id_inscripcion,
            fecha,
            estado,
            ap_nombre,
            ap_doc,
            ap_edad,
            ap_email,
            ap_tel,
            c_codigo,
            c_nombre,
            c_desc,
            c_horas,
            m_nombre,
        ) = fila
        aprendiz = Aprendiz(ap_nombre, ap_doc, ap_edad, ap_email, ap_tel)
        curso = Curso(c_codigo, c_nombre, c_desc, c_horas, _crear_modalidad(m_nombre))
        inscripcion = Inscripcion(aprendiz, curso, fecha.isoformat(), estado)
        self._cargar_calificaciones(cur, id_inscripcion, inscripcion)
        return inscripcion

    def obtener_por_id(self, id_entidad: str) -> Optional[Inscripcion]:
        doc_aprendiz, cod_curso = self._separar_clave(id_entidad)
        if not doc_aprendiz or not cod_curso:
            return None
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT i.id_inscripcion, i.fecha_inscripcion, i.estado,
                           p.nombre, p.documento, p.edad, a.email, a.telefono,
                           c.codigo, c.nombre, c.descripcion, c.duracion_horas, m.nombre
                    FROM inscripciones i
                    INNER JOIN aprendices a ON a.id_persona = i.id_aprendiz
                    INNER JOIN personas p ON p.id_persona = a.id_persona
                    INNER JOIN cursos c ON c.id_curso = i.id_curso
                    INNER JOIN modalidades m ON m.id_modalidad = c.id_modalidad
                    WHERE p.documento = %s AND c.codigo = %s
                    """,
                    (doc_aprendiz, cod_curso),
                )
                fila = cur.fetchone()
                return self._construir_inscripcion(cur, fila) if fila else None

    def listar(self) -> List[Inscripcion]:
        inscripciones: List[Inscripcion] = []
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT i.id_inscripcion, i.fecha_inscripcion, i.estado,
                           p.nombre, p.documento, p.edad, a.email, a.telefono,
                           c.codigo, c.nombre, c.descripcion, c.duracion_horas, m.nombre
                    FROM inscripciones i
                    INNER JOIN aprendices a ON a.id_persona = i.id_aprendiz
                    INNER JOIN personas p ON p.id_persona = a.id_persona
                    INNER JOIN cursos c ON c.id_curso = i.id_curso
                    INNER JOIN modalidades m ON m.id_modalidad = c.id_modalidad
                    ORDER BY i.id_inscripcion ASC
                    """
                )
                for fila in cur.fetchall():
                    inscripciones.append(self._construir_inscripcion(cur, fila))
        return inscripciones

    def eliminar(self, id_entidad: str) -> bool:
        doc_aprendiz, cod_curso = self._separar_clave(id_entidad)
        if not doc_aprendiz or not cod_curso:
            return False
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM inscripciones i
                    USING aprendices a, personas p, cursos c
                    WHERE i.id_aprendiz = a.id_persona
                      AND a.id_persona = p.id_persona
                      AND i.id_curso = c.id_curso
                      AND p.documento = %s
                      AND c.codigo = %s
                    """,
                    (doc_aprendiz, cod_curso),
                )
                eliminado = cur.rowcount > 0
            conn.commit()
            return eliminado

    def _obtener_id_inscripcion(self, cur, inscripcion: Inscripcion) -> int:
        cur.execute(
            """
            SELECT i.id_inscripcion
            FROM inscripciones i
            INNER JOIN aprendices a ON a.id_persona = i.id_aprendiz
            INNER JOIN personas p ON p.id_persona = a.id_persona
            INNER JOIN cursos c ON c.id_curso = i.id_curso
            WHERE p.documento = %s AND c.codigo = %s
            """,
            (inscripcion.get_aprendiz().get_documento(), inscripcion.get_curso().get_codigo()),
        )
        fila = cur.fetchone()
        if not fila:
            raise ValueError("No existe la inscripción en la base de datos.")
        return fila[0]

    def agregar_calificacion(self, inscripcion: Inscripcion, calificacion: Calificacion) -> None:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                id_inscripcion = self._obtener_id_inscripcion(cur, inscripcion)
                cur.execute(
                    """
                    INSERT INTO calificaciones (id_inscripcion, nota, descripcion)
                    VALUES (%s, %s, %s)
                    """,
                    (id_inscripcion, calificacion.get_nota(), calificacion.get_descripcion()),
                )
            conn.commit()

    def modificar_calificacion(self, inscripcion: Inscripcion, indice: int, nueva_nota: float) -> None:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                id_inscripcion = self._obtener_id_inscripcion(cur, inscripcion)
                cur.execute(
                    """
                    SELECT id_calificacion
                    FROM calificaciones
                    WHERE id_inscripcion = %s
                    ORDER BY id_calificacion ASC
                    """,
                    (id_inscripcion,),
                )
                ids = [fila[0] for fila in cur.fetchall()]
                if not (0 <= indice < len(ids)):
                    raise IndexError("Índice de calificación inválido.")
                cur.execute(
                    "UPDATE calificaciones SET nota = %s WHERE id_calificacion = %s",
                    (round(float(nueva_nota), 2), ids[indice]),
                )
            conn.commit()

    def actualizar_estado(self, inscripcion: Inscripcion, nuevo_estado: str) -> None:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                id_inscripcion = self._obtener_id_inscripcion(cur, inscripcion)
                cur.execute(
                    "UPDATE inscripciones SET estado = %s WHERE id_inscripcion = %s",
                    (nuevo_estado, id_inscripcion),
                )
            conn.commit()
