from abc import ABC, abstractmethod


class Calculable(ABC):
    "ISP: solo las clases que calculan promedios implementan este contrato."

    @abstractmethod
    def calcular_promedio(self) -> float:
        ...