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