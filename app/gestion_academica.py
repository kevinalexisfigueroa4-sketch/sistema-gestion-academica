import os
from app.infraestructura.conexion_pg import ConexionPostgreSQL
from app.repositorios.postgres.repositorio_aprendices_pg import RepositorioAprendicesPG
from app.repositorios.postgres.repositorio_cursos_pg import RepositorioCursosPG
from app.repositorios.postgres.repositorio_inscripciones_pg import RepositorioInscripcionesPG
from app.repositorios.postgres.repositorio_profesores_pg import RepositorioProfesoresPG
from app.repositorios.repositorio_aprendices import RepositorioAprendices
from app.repositorios.repositorio_cursos import RepositorioCursos
from app.repositorios.repositorio_inscripciones import RepositorioInscripciones
from app.repositorios.repositorio_profesores import RepositorioProfesores
from app.servicios.servicio_aprendices import ServicioAprendices
from app.servicios.servicio_calificaciones import ServicioCalificaciones
from app.servicios.servicio_cursos import ServicioCursos
from app.servicios.servicio_informes import ServicioInformes
from app.servicios.servicio_inscripciones import ServicioInscripciones
from app.servicios.servicio_profesores import ServicioProfesores


class GestionAcademica:
    """Coordina los servicios (Patrón Facade) aplicando DIP sobre los repositorios."""

    def __init__(self, backend: str = None):
        modo = (backend or os.getenv("STORAGE_BACKEND", "postgres")).strip().lower()
        self.backend_activo = modo

        if modo == "postgres":
            conexion = ConexionPostgreSQL()
            conexion.inicializar_esquema()
            repo_profesores = RepositorioProfesoresPG(conexion)
            repo_aprendices = RepositorioAprendicesPG(conexion)
            repo_cursos = RepositorioCursosPG(conexion)
            repo_inscripciones = RepositorioInscripcionesPG(conexion)
        else:
            repo_profesores = RepositorioProfesores()
            repo_aprendices = RepositorioAprendices()
            repo_cursos = RepositorioCursos()
            repo_inscripciones = RepositorioInscripciones()

        self.profesores = ServicioProfesores(repo_profesores)
        self.aprendices = ServicioAprendices(repo_aprendices)
        self.cursos = ServicioCursos(repo_cursos)
        self.inscripciones = ServicioInscripciones(repo_inscripciones)
        self.calificaciones = ServicioCalificaciones(self.inscripciones)
        self.informes = ServicioInformes(self.inscripciones)
