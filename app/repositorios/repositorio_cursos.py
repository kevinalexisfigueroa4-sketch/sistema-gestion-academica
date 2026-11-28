from app.repositorios.repositorio_memoria import RepositorioMemoria
from app.modelos.curso import Curso


class RepositorioCursos(RepositorioMemoria[Curso]):
    def __init__(self):
        super().__init__(id_getter=lambda c: c.get_codigo())