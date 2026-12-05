from datetime import date
from app.interfaces.repositorio import Repositorio
from app.modelos.inscripcion import Inscripcion


class ServicioInscripciones:
    def __init__(self, repo: Repositorio[Inscripcion]):
        self.__repo = repo

    def inscribir(self, aprendiz, curso, fecha: str = None) -> Inscripcion:
        fecha = fecha or date.today().isoformat()
        clave = f"{aprendiz.get_documento()}-{curso.get_codigo()}"
        if self.__repo.obtener_por_id(clave):
            raise ValueError("El aprendiz ya está inscrito en este curso.")
        inscripcion = Inscripcion(aprendiz, curso, fecha)
        self.__repo.guardar(inscripcion)
        curso.agregar_inscripcion(inscripcion)
        return inscripcion

    def listar(self):
        return self.__repo.listar()

    def cursos_de_aprendiz(self, aprendiz) -> list:
        return [
            i.get_curso() for i in self.__repo.listar()
            if i.get_aprendiz().get_documento() == aprendiz.get_documento()
        ]

    def aprendices_de_curso(self, curso) -> list:
        return [
            i.get_aprendiz() for i in self.__repo.listar()
            if i.get_curso().get_codigo() == curso.get_codigo()
        ]

    def buscar_inscripcion(self, aprendiz, curso):
        clave = f"{aprendiz.get_documento()}-{curso.get_codigo()}"
        return self.__repo.obtener_por_id(clave)

    def inscripciones_de_curso(self, curso) -> list:
        return [
            i for i in self.__repo.listar()
            if i.get_curso().get_codigo() == curso.get_codigo()
        ]

    def registrar_calificacion(self, inscripcion: Inscripcion, calificacion) -> None:
        inscripcion.agregar_calificacion(calificacion)
        if hasattr(self.__repo, "agregar_calificacion"):
            self.__repo.agregar_calificacion(inscripcion, calificacion)

    def modificar_calificacion(self, inscripcion: Inscripcion, indice: int, nueva_nota: float) -> None:
        inscripcion.modificar_calificacion(indice, nueva_nota)
        if hasattr(self.__repo, "modificar_calificacion"):
            self.__repo.modificar_calificacion(inscripcion, indice, nueva_nota)

    def cambiar_estado(self, aprendiz, curso, nuevo_estado: str) -> Inscripcion:
        estados_validos = {"Activa", "Finalizada", "Cancelada", "Retirada"}
        if nuevo_estado not in estados_validos:
            raise ValueError(f"Estado inválido. Debe ser uno de: {', '.join(sorted(estados_validos))}.")
        inscripcion = self.buscar_inscripcion(aprendiz, curso)
        if not inscripcion:
            raise ValueError("No existe inscripción para ese aprendiz y curso.")
        inscripcion.set_estado(nuevo_estado)
        if hasattr(self.__repo, "actualizar_estado"):
            self.__repo.actualizar_estado(inscripcion, nuevo_estado)
        return inscripcion