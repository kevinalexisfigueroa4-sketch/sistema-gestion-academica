from app.interfaces.repositorio import Repositorio
from app.modelos.aprendiz import Aprendiz


class ServicioAprendices:
    def __init__(self, repo: Repositorio[Aprendiz]):
        self.__repo = repo

    def registrar(self, nombre: str, documento: str, edad: int, email: str, telefono: str) -> Aprendiz:
        if self.__repo.obtener_por_id(documento.strip()):
            raise ValueError("Ya existe un aprendiz con ese documento.")
        aprendiz = Aprendiz(nombre, documento, edad, email, telefono)
        self.__repo.guardar(aprendiz)
        return aprendiz

    def listar(self):
        return self.__repo.listar()

    def buscar_por_documento(self, documento: str):
        return self.__repo.obtener_por_id(documento.strip())