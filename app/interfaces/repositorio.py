from abc import ABC, abstractmethod
from typing import Generic, TypeVar, List, Optional

T = TypeVar('T')


class Repositorio(ABC, Generic[T]):
    "Contrato de almacenamiento. DIP: la lógica depende de esta abstracción."

    @abstractmethod
    def guardar(self, entidad: T) -> None:
        ...

    @abstractmethod
    def obtener_por_id(self, id_entidad: str) -> Optional[T]:
        ...

    @abstractmethod
    def listar(self) -> List[T]:
        ...

    @abstractmethod
    def eliminar(self, id_entidad: str) -> bool:
        ...