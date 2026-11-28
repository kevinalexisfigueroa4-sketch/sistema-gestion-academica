from abc import ABC, abstractmethod


class ModalidadCurso(ABC):
    """OCP: nuevas modalidades se agregan sin modificar Curso."""

    @abstractmethod
    def descripcion_modalidad(self) -> str:
        ...

    @abstractmethod
    def get_nombre_modalidad(self) -> str:
        ...


class FormacionTitulada(ModalidadCurso):
    def descripcion_modalidad(self) -> str:
        return "Formación Titulada"

    def get_nombre_modalidad(self) -> str:
        return "Titulada"


class FormacionComplementaria(ModalidadCurso):
    def descripcion_modalidad(self) -> str:
        return "Formación Complementaria"

    def get_nombre_modalidad(self) -> str:
        return "Complementaria"


class Curso:
    def __init__(self, codigo: str, nombre: str, descripcion: str, duracion_horas: int, modalidad: ModalidadCurso):
        self.__codigo = codigo.strip()
        self.__nombre = nombre.strip()
        self.__descripcion = descripcion.strip()
        self.__duracion_horas = int(duracion_horas)
        self.__modalidad = modalidad
        self.__profesor = None
        self.__inscripciones = []

        if not self.__codigo or not self.__nombre:
            raise ValueError("Código y nombre son obligatorios.")
        if self.__duracion_horas <= 0:
            raise ValueError("La duración en horas debe ser mayor a 0.")

    def get_codigo(self) -> str:
        return self.__codigo

    def get_nombre(self) -> str:
        return self.__nombre

    def get_descripcion(self) -> str:
        return self.__descripcion

    def get_duracion_horas(self) -> int:
        return self.__duracion_horas

    def get_modalidad(self) -> ModalidadCurso:
        return self.__modalidad

    def get_profesor(self):
        return self.__profesor

    def get_inscripciones(self) -> list:
        return list(self.__inscripciones)

    def asignar_profesor(self, profesor) -> None:
        self.__profesor = profesor
        profesor.asignar_curso(self)

    def agregar_inscripcion(self, inscripcion) -> None:
        self.__inscripciones.append(inscripcion)

    def mostrar_informacion(self) -> str:
        prof = self.__profesor.get_nombre() if self.__profesor else "Sin asignar"
        return (
            f"[CURSO] {self.__codigo} - {self.__nombre} | "
            f"{self.__modalidad.descripcion_modalidad()} | "
            f"{self.__duracion_horas}h | Prof: {prof}"
        )