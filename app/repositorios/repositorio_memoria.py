from typing import TypeVar, List, Optional
from app.interfaces.repositorio import Repositorio

T = TypeVar('T')


class RepositorioMemoria(Repositorio[T]):
    "Implementación temporal en memoria. SRP: solo almacena."

    def __init__(self, id_getter=lambda e: e.get_documento()):
        self._items: List[T] = []
        self._id_getter = id_getter

    def guardar(self, entidad: T) -> None:
        self._items.append(entidad)

    def obtener_por_id(self, id_entidad: str) -> Optional[T]:
        for item in self._items:
            if self._id_getter(item) == id_entidad:
                return item
        return None

    def listar(self) -> List[T]:
        return list(self._items)

    def eliminar(self, id_entidad: str) -> bool:
        for i, item in enumerate(self._items):
            if self._id_getter(item) == id_entidad:
                self._items.pop(i)
                return True
        return False