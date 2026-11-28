from app.repositorios.repositorio_memoria import RepositorioMemoria
from app.modelos.profesor import Profesor


class RepositorioProfesores(RepositorioMemoria[Profesor]):
    def __init__(self):
        super().__init__(id_getter=lambda p: p.get_documento())