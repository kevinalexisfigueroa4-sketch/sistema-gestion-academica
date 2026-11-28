from app.modelos.persona import Persona


class Aprendiz(Persona):
    def __init__(self, nombre: str, documento: str, edad: int, email: str, telefono: str):
        super().__init__(nombre, documento, edad)
        self.__email = ""
        self.__telefono = ""
        self.set_email(email)
        self.set_telefono(telefono)

    def set_email(self, v: str) -> None:
        if not v or "@" not in v or "." not in v:
            raise ValueError("Email inválido.")
        self.__email = v.strip()

    def set_telefono(self, v: str) -> None:
        if not v or not v.strip().isdigit():
            raise ValueError("Teléfono inválido (solo números).")
        self.__telefono = v.strip()

    def get_email(self) -> str:
        return self.__email

    def get_telefono(self) -> str:
        return self.__telefono

    def mostrar_informacion(self) -> str:
        return (
            f"[APRENDIZ] {self.get_nombre()} | Doc: {self.get_documento()} | "
            f"Edad: {self.get_edad()} | Email: {self.__email} | Tel: {self.__telefono}"
        )

    def obtener_rol(self) -> str:
        return "Aprendiz"