from app.repositorios.repositorio_memoria import RepositorioMemoria
from app.modelos.inscripcion import Inscripcion


class RepositorioInscripciones(RepositorioMemoria[Inscripcion]):
    def __init__(self):
        super().__init__(
            id_getter=lambda i: f"{i.get_aprendiz().get_documento()}-{i.get_curso().get_codigo()}"
        )