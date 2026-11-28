from app.interfaces.repositorio import Repositorio
from app.modelos.profesor import Profesor


class ServicioProfesores:
    def __init__(self, repo: Repositorio[Profesor]):
        self.__repo = repo

    def registrar(self, nombre: str, documento: str, edad: int, profesion: str, codigo: str, especialidad: str) -> Profesor:
        if self.__repo.obtener_por_id(documento.strip()):
            raise ValueError("Ya existe un profesor con ese documento.")
        profesor = Profesor(nombre, documento, edad, profesion, codigo, especialidad)
        self.__repo.guardar(profesor)
        return profesor

    def listar(self):
        return self.__repo.listar()

    def buscar_por_documento(self, documento: str):
        return self.__repo.obtener_por_id(documento.strip())