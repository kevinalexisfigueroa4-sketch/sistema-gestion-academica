from abc import ABC, abstractmethod


class Notificable(ABC):
    "ISP: contrato separado para notificaciones."

    @abstractmethod
    def notificar(self, mensaje: str) -> None:
        ...