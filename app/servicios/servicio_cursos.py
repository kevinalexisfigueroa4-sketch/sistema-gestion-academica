from app.interfaces.repositorio import Repositorio
from app.modelos.curso import Curso


class ServicioCursos:
    def __init__(self, repo: Repositorio[Curso]):
        self.__repo = repo

    def registrar(self, curso: Curso) -> None:
        if self.__repo.obtener_por_id(curso.get_codigo()):
            raise ValueError("Ya existe un curso con ese código.")
        self.__repo.guardar(curso)

    def listar(self):
        return self.__repo.listar()

    def buscar_por_codigo(self, codigo: str):
        return self.__repo.obtener_por_id(codigo.strip())

    def asignar_profesor(self, curso: Curso, profesor) -> None:
        curso.asignar_profesor(profesor)
        if hasattr(self.__repo, "asignar_profesor"):
            self.__repo.asignar_profesor(curso.get_codigo(), profesor.get_documento())