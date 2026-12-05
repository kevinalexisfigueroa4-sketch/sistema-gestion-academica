from typing import List, Optional
from app.infraestructura.conexion_pg import ConexionPostgreSQL
from app.interfaces.repositorio import Repositorio
from app.modelos.curso import Curso, FormacionComplementaria, FormacionTitulada
from app.modelos.profesor import Profesor


def _crear_modalidad(nombre: str):
    if nombre.strip().lower() == "titulada":
        return FormacionTitulada()
    return FormacionComplementaria()


class RepositorioCursosPG(Repositorio[Curso]):
    """Implementación PostgreSQL del repositorio de cursos."""

    def __init__(self, conexion: ConexionPostgreSQL):
        self.__conexion = conexion

    def guardar(self, entidad: Curso) -> None:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id_modalidad FROM modalidades WHERE LOWER(nombre) = LOWER(%s)",
                    (entidad.get_modalidad().get_nombre_modalidad(),),
                )
                fila_mod = cur.fetchone()
                if not fila_mod:
                    raise ValueError(
                        f"La modalidad '{entidad.get_modalidad().get_nombre_modalidad()}' no existe en la base de datos."
                    )
                id_modalidad = fila_mod[0]

                id_profesor = None
                if entidad.get_profesor() is not None:
                    cur.execute(
                        """
                        SELECT pr.id_persona
                        FROM profesores pr
                        INNER JOIN personas p ON p.id_persona = pr.id_persona
                        WHERE p.documento = %s
                        """,
                        (entidad.get_profesor().get_documento(),),
                    )
                    fila_prof = cur.fetchone()
                    if fila_prof:
                        id_profesor = fila_prof[0]

                cur.execute(
                    """
                    INSERT INTO cursos (codigo, nombre, descripcion, duracion_horas, id_modalidad, id_profesor)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        entidad.get_codigo(),
                        entidad.get_nombre(),
                        entidad.get_descripcion(),
                        entidad.get_duracion_horas(),
                        id_modalidad,
                        id_profesor,
                    ),
                )
            conn.commit()

    def asignar_profesor(self, codigo_curso: str, documento_profesor: str) -> None:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE cursos
                    SET id_profesor = (
                        SELECT pr.id_persona
                        FROM profesores pr
                        INNER JOIN personas p ON p.id_persona = pr.id_persona
                        WHERE p.documento = %s
                    )
                    WHERE codigo = %s
                    """,
                    (documento_profesor.strip(), codigo_curso.strip()),
                )
            conn.commit()

    def _construir_curso(self, fila) -> Curso:
        (
            codigo,
            nombre,
            descripcion,
            duracion_horas,
            mod_nombre,
            prof_nombre,
            prof_doc,
            prof_edad,
            prof_profesion,
            prof_codigo,
            prof_esp,
        ) = fila
        curso = Curso(codigo, nombre, descripcion, duracion_horas, _crear_modalidad(mod_nombre))
        if prof_doc is not None:
            profesor = Profesor(prof_nombre, prof_doc, prof_edad, prof_profesion, prof_codigo, prof_esp)
            curso.asignar_profesor(profesor)
        return curso

    def obtener_por_id(self, id_entidad: str) -> Optional[Curso]:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT c.codigo, c.nombre, c.descripcion, c.duracion_horas, m.nombre,
                           p.nombre, p.documento, p.edad, pr.profesion, pr.codigo, pr.especialidad
                    FROM cursos c
                    INNER JOIN modalidades m ON m.id_modalidad = c.id_modalidad
                    LEFT JOIN profesores pr ON pr.id_persona = c.id_profesor
                    LEFT JOIN personas p ON p.id_persona = pr.id_persona
                    WHERE c.codigo = %s
                    """,
                    (id_entidad.strip(),),
                )
                fila = cur.fetchone()
                return self._construir_curso(fila) if fila else None

    def listar(self) -> List[Curso]:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT c.codigo, c.nombre, c.descripcion, c.duracion_horas, m.nombre,
                           p.nombre, p.documento, p.edad, pr.profesion, pr.codigo, pr.especialidad
                    FROM cursos c
                    INNER JOIN modalidades m ON m.id_modalidad = c.id_modalidad
                    LEFT JOIN profesores pr ON pr.id_persona = c.id_profesor
                    LEFT JOIN personas p ON p.id_persona = pr.id_persona
                    ORDER BY c.codigo
                    """
                )
                return [self._construir_curso(fila) for fila in cur.fetchall()]

    def eliminar(self, id_entidad: str) -> bool:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM cursos WHERE codigo = %s", (id_entidad.strip(),))
                eliminado = cur.rowcount > 0
            conn.commit()
            return eliminado
