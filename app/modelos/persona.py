from abc import ABC, abstractmethod


class Persona(ABC):
    "Clase abstracta con encapsulamiento y validaciones."

    def __init__(self, nombre: str, documento: str, edad: int):
        self.__nombre = ""
        self.__documento = ""
        self.__edad = 0
        self.set_nombre(nombre)
        self.set_documento(documento)
        self.set_edad(edad)

    def get_nombre(self) -> str:
        return self.__nombre

    def get_documento(self) -> str:
        return self.__documento

    def get_edad(self) -> int:
        return self.__edad

    def set_nombre(self, valor: str) -> None:
        if not valor or len(valor.strip()) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres.")
        self.__nombre = valor.strip()

    def set_documento(self, valor: str) -> None:
        if not valor or not valor.strip().isdigit():
            raise ValueError("El documento debe contener solo números.")
        self.__documento = valor.strip()

    def set_edad(self, valor: int) -> None:
        if valor < 0 or valor > 120:
            raise ValueError("La edad debe estar entre 0 y 120.")
        self.__edad = int(valor)

    @abstractmethod
    def mostrar_informacion(self) -> str:
        ...

    @abstractmethod
    def obtener_rol(self) -> str:
        ...