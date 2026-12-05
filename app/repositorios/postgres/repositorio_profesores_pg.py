from typing import List, Optional
from app.infraestructura.conexion_pg import ConexionPostgreSQL
from app.interfaces.repositorio import Repositorio
from app.modelos.curso import Curso, FormacionComplementaria, FormacionTitulada
from app.modelos.profesor import Profesor


def _crear_modalidad(nombre: str):
    if nombre.strip().lower() == "titulada":
        return FormacionTitulada()
    return FormacionComplementaria()


class RepositorioProfesoresPG(Repositorio[Profesor]):
    """Implementación PostgreSQL del repositorio de profesores."""

    def __init__(self, conexion: ConexionPostgreSQL):
        self.__conexion = conexion

    def guardar(self, entidad: Profesor) -> None:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO personas (documento, nombre, edad)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (documento) DO UPDATE
                        SET nombre = EXCLUDED.nombre,
                            edad = EXCLUDED.edad
                    RETURNING id_persona
                    """,
                    (entidad.get_documento(), entidad.get_nombre(), entidad.get_edad()),
                )
                id_persona = cur.fetchone()[0]
                cur.execute(
                    """
                    INSERT INTO profesores (id_persona, codigo, profesion, especialidad)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        id_persona,
                        entidad.get_codigo(),
                        entidad.get_profesion(),
                        entidad.get_especialidad(),
                    ),
                )
            conn.commit()

    def _cargar_cursos(self, cur, id_persona: int, profesor: Profesor) -> None:
        cur.execute(
            """
            SELECT c.codigo, c.nombre, c.descripcion, c.duracion_horas, m.nombre
            FROM cursos c
            INNER JOIN modalidades m ON m.id_modalidad = c.id_modalidad
            WHERE c.id_profesor = %s
            ORDER BY c.codigo
            """,
            (id_persona,),
        )
        for codigo, nombre, descripcion, duracion, mod_nombre in cur.fetchall():
            curso = Curso(codigo, nombre, descripcion, duracion, _crear_modalidad(mod_nombre))
            profesor.asignar_curso(curso)

    def obtener_por_id(self, id_entidad: str) -> Optional[Profesor]:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.id_persona, p.nombre, p.documento, p.edad,
                           pr.profesion, pr.codigo, pr.especialidad
                    FROM profesores pr
                    INNER JOIN personas p ON p.id_persona = pr.id_persona
                    WHERE p.documento = %s
                    """,
                    (id_entidad.strip(),),
                )
                fila = cur.fetchone()
                if not fila:
                    return None
                id_persona, nombre, documento, edad, profesion, codigo, especialidad = fila
                profesor = Profesor(nombre, documento, edad, profesion, codigo, especialidad)
                self._cargar_cursos(cur, id_persona, profesor)
                return profesor

    def listar(self) -> List[Profesor]:
        profesores: List[Profesor] = []
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.id_persona, p.nombre, p.documento, p.edad,
                           pr.profesion, pr.codigo, pr.especialidad
                    FROM profesores pr
                    INNER JOIN personas p ON p.id_persona = pr.id_persona
                    ORDER BY p.nombre
                    """
                )
                filas = cur.fetchall()
                for id_persona, nombre, documento, edad, profesion, codigo, especialidad in filas:
                    profesor = Profesor(nombre, documento, edad, profesion, codigo, especialidad)
                    self._cargar_cursos(cur, id_persona, profesor)
                    profesores.append(profesor)
        return profesores

    def eliminar(self, id_entidad: str) -> bool:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM profesores
                    WHERE id_persona = (
                        SELECT id_persona FROM personas WHERE documento = %s
                    )
                    """,
                    (id_entidad.strip(),),
                )
                eliminado = cur.rowcount > 0
            conn.commit()
            return eliminado
