from typing import List, Optional
from app.infraestructura.conexion_pg import ConexionPostgreSQL
from app.interfaces.repositorio import Repositorio
from app.modelos.aprendiz import Aprendiz


class RepositorioAprendicesPG(Repositorio[Aprendiz]):
    """Implementación PostgreSQL del repositorio de aprendices."""

    def __init__(self, conexion: ConexionPostgreSQL):
        self.__conexion = conexion

    def guardar(self, entidad: Aprendiz) -> None:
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
                    INSERT INTO aprendices (id_persona, email, telefono)
                    VALUES (%s, %s, %s)
                    """,
                    (id_persona, entidad.get_email(), entidad.get_telefono()),
                )
            conn.commit()

    def obtener_por_id(self, id_entidad: str) -> Optional[Aprendiz]:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.nombre, p.documento, p.edad, a.email, a.telefono
                    FROM aprendices a
                    INNER JOIN personas p ON p.id_persona = a.id_persona
                    WHERE p.documento = %s
                    """,
                    (id_entidad.strip(),),
                )
                fila = cur.fetchone()
                if not fila:
                    return None
                return Aprendiz(*fila)

    def listar(self) -> List[Aprendiz]:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.nombre, p.documento, p.edad, a.email, a.telefono
                    FROM aprendices a
                    INNER JOIN personas p ON p.id_persona = a.id_persona
                    ORDER BY p.nombre
                    """
                )
                return [Aprendiz(*fila) for fila in cur.fetchall()]

    def eliminar(self, id_entidad: str) -> bool:
        with self.__conexion.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM aprendices
                    WHERE id_persona = (
                        SELECT id_persona FROM personas WHERE documento = %s
                    )
                    """,
                    (id_entidad.strip(),),
                )
                eliminado = cur.rowcount > 0
            conn.commit()
            return eliminado
