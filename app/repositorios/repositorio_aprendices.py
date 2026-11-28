from app.repositorios.repositorio_memoria import RepositorioMemoria
from app.modelos.aprendiz import Aprendiz


class RepositorioAprendices(RepositorioMemoria[Aprendiz]):
    def __init__(self):
        super().__init__(id_getter=lambda a: a.get_documento())