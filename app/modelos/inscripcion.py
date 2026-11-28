from app.interfaces.calculable import Calculable
from app.modelos.calificacion import Calificacion


class Inscripcion(Calculable):
    NOTA_APROBACION = 3.0
    MIN_CALIFICACIONES = 3

    def __init__(self, aprendiz, curso, fecha: str, estado: str = "Activa"):
        self.__aprendiz = aprendiz
        self.__curso = curso
        self.__fecha = fecha
        self.__estado = estado
        self.__calificaciones = []

    def get_aprendiz(self):
        return self.__aprendiz

    def get_curso(self):
        return self.__curso

    def get_fecha(self) -> str:
        return self.__fecha

    def get_estado(self) -> str:
        return self.__estado

    def get_calificaciones(self) -> list:
        return list(self.__calificaciones)

    def set_estado(self, estado: str) -> None:
        self.__estado = estado

    def agregar_calificacion(self, calificacion: Calificacion) -> None:
        self.__calificaciones.append(calificacion)

    def modificar_calificacion(self, indice: int, nueva_nota: float) -> None:
        if 0 <= indice < len(self.__calificaciones):
            self.__calificaciones[indice].set_nota(nueva_nota)
        else:
            raise IndexError("Índice de calificación inválido.")

    def calcular_promedio(self) -> float:
        if not self.__calificaciones:
            return 0.0
        return round(
            sum(c.get_nota() for c in self.__calificaciones) / len(self.__calificaciones),
            2
        )

    def aprobo(self) -> bool:
        if len(self.__calificaciones) < self.MIN_CALIFICACIONES:
            return False
        return self.calcular_promedio() >= self.NOTA_APROBACION

    def estado_academico(self) -> str:
        if len(self.__calificaciones) < self.MIN_CALIFICACIONES:
            return "Pendiente (mínimo 3 notas)"
        return "Aprobado" if self.aprobo() else "Reprobado"

    def mostrar_informacion(self) -> str:
        return (
            f"Inscripción: {self.__aprendiz.get_nombre()} -> {self.__curso.get_nombre()} | "
            f"Fecha: {self.__fecha} | Estado: {self.__estado} | "
            f"Promedio: {self.calcular_promedio():.2f} | {self.estado_academico()}"
        )