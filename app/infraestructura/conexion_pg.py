import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class ConexionPostgreSQL:
    """SRP: administra la conexión y la inicialización del esquema en PostgreSQL."""

    def __init__(
        self,
        host: str = None,
        port: int = None,
        dbname: str = None,
        user: str = None,
        password: str = None,
    ):
        self.__host = host or os.getenv("PGHOST", "localhost")
        self.__port = int(port or os.getenv("PGPORT", "5432"))
        self.__dbname = dbname or os.getenv("PGDATABASE", "sistema_gestion_academica")
        self.__user = user or os.getenv("PGUSER", "postgres")
        self.__password = password if password is not None else os.getenv("PGPASSWORD", "")

    def conectar(self):
        """Abre y retorna una conexión activa usando psycopg (v3) o psycopg2."""
        try:
            import psycopg
            return psycopg.connect(
                host=self.__host,
                port=self.__port,
                dbname=self.__dbname,
                user=self.__user,
                password=self.__password,
            )
        except ImportError:
            try:
                import psycopg2
                return psycopg2.connect(
                    host=self.__host,
                    port=self.__port,
                    dbname=self.__dbname,
                    user=self.__user,
                    password=self.__password,
                )
            except ImportError as exc:
                raise RuntimeError(
                    "No se encontró el driver de PostgreSQL. Instala las dependencias con: "
                    "pip install -r requirements.txt"
                ) from exc

    def inicializar_esquema(self, ruta_sql: Path = None) -> None:
        """Ejecuta el script DDL inicial (database/01_schema.sql) de forma idempotente."""
        ruta = ruta_sql or Path(__file__).resolve().parents[2] / "database" / "01_schema.sql"
        sql = ruta.read_text(encoding="utf-8")
        with self.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
            conn.commit()
