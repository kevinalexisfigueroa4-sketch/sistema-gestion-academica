from app.modelos.calificacion import Calificacion


class ServicioCalificaciones:
    def __init__(self, servicio_inscripciones):
        self.__inscripciones = servicio_inscripciones

    def registrar(self, aprendiz, curso, nota: float, descripcion: str = ""):
        inscripcion = self.__inscripciones.buscar_inscripcion(aprendiz, curso)
        if not inscripcion:
            raise ValueError("No existe inscripción para ese aprendiz y curso.")
        self.__inscripciones.registrar_calificacion(inscripcion, Calificacion(nota, descripcion))
        return inscripcion

    def modificar(self, aprendiz, curso, indice: int, nueva_nota: float) -> None:
        inscripcion = self.__inscripciones.buscar_inscripcion(aprendiz, curso)
        if not inscripcion:
            raise ValueError("No existe inscripción para ese aprendiz y curso.")
        self.__inscripciones.modificar_calificacion(inscripcion, indice, nueva_nota)

    def consultar(self, aprendiz, curso) -> dict:
        inscripcion = self.__inscripciones.buscar_inscripcion(aprendiz, curso)
        if not inscripcion:
            raise ValueError("No existe inscripción para ese aprendiz y curso.")
        return {
            "calificaciones": [c.get_nota() for c in inscripcion.get_calificaciones()],
            "promedio": inscripcion.calcular_promedio(),
            "estado": inscripcion.estado_academico()
        }