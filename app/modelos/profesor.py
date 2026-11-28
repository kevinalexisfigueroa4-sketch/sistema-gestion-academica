from app.modelos.persona import Persona


class Profesor(Persona):
    def __init__(self, nombre: str, documento: str, edad: int, profesion: str, codigo: str, especialidad: str):
        super().__init__(nombre, documento, edad)
        self.__profesion = ""
        self.__codigo = ""
        self.__especialidad = ""
        self.__cursos_asignados = []
        self.set_profesion(profesion)
        self.set_codigo(codigo)
        self.set_especialidad(especialidad)

    def set_profesion(self, v: str) -> None:
        if not v or len(v.strip()) < 3:
            raise ValueError("Profesión inválida.")
        self.__profesion = v.strip()

    def set_codigo(self, v: str) -> None:
        if not v or len(v.strip()) < 3:
            raise ValueError("Código inválido.")
        self.__codigo = v.strip()

    def set_especialidad(self, v: str) -> None:
        if not v or len(v.strip()) < 3:
            raise ValueError("Especialidad inválida.")
        self.__especialidad = v.strip()

    def get_profesion(self) -> str:
        return self.__profesion

    def get_codigo(self) -> str:
        return self.__codigo

    def get_especialidad(self) -> str:
        return self.__especialidad

    def get_cursos_asignados(self) -> list:
        return list(self.__cursos_asignados)

    def asignar_curso(self, curso) -> None:
        if curso not in self.__cursos_asignados:
            self.__cursos_asignados.append(curso)

    def mostrar_informacion(self) -> str:
        return (
            f"[PROFESOR] {self.get_nombre()} | Doc: {self.get_documento()} | "
            f"Código: {self.__codigo} | {self.__profesion} | Esp: {self.__especialidad}"
        )

    def obtener_rol(self) -> str:
        return "Profesor"