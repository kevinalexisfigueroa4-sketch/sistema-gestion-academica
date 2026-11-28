from app.interfaces.calculable import Calculable


class Calificacion(Calculable):
    NOTA_MIN = 0.0
    NOTA_MAX = 5.0

    def __init__(self, nota: float, descripcion: str = ""):
        self.__nota = 0.0
        self.__descripcion = descripcion
        self.set_nota(nota)

    def set_nota(self, v: float) -> None:
        try:
            v = float(v)
        except (TypeError, ValueError):
            raise ValueError("La nota debe ser numérica.")
        if not (self.NOTA_MIN <= v <= self.NOTA_MAX):
            raise ValueError(f"Nota fuera de rango [{self.NOTA_MIN}-{self.NOTA_MAX}].")
        self.__nota = round(v, 2)

    def get_nota(self) -> float:
        return self.__nota

    def get_descripcion(self) -> str:
        return self.__descripcion

    def calcular_promedio(self) -> float:
        return self.__nota