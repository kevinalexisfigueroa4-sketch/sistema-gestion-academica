# Sistema de Gestión Académica

Aplicación desarrollada en **Python (3.10+)** bajo los pilares de la **Programación Orientada a Objetos (POO)** y los principios **SOLID**, orientada a gestionar los procesos de formación titulada y complementaria: profesores, aprendices, cursos, inscripciones, calificaciones e informes académicos.

El proyecto se encuentra en proceso de migración progresiva desde una aplicación de consola con persistencia en memoria hacia una arquitectura con **base de datos relacional (PostgreSQL)** y **API REST** sin frameworks automáticos.

---

## Requisitos

- Python 3.10 o superior
- Git
- PostgreSQL 15 o superior *(para la fase de implementación de base de datos)*

---

## Ejecución del aplicativo actual (consola)

```bash
python main.py
```

---

## Documentación — Fase 1: Análisis y Diseño de Base de Datos

Toda la documentación de la **Primera Entrega** se encuentra organizada en `docs/fase1/`:

1. [01. Análisis del sistema actual](docs/fase1/01_analisis_sistema_actual.md) — Clases existentes, atributos, métodos, responsabilidades, relaciones en memoria, almacenamiento temporal y operaciones de usuario.
2. [02. Entidades, atributos y relaciones](docs/fase1/02_entidades_y_relaciones.md) — Entidades del dominio (`Persona`, `Profesor`, `Aprendiz`, `Modalidad`, `Curso`, `Inscripcion`, `Calificacion`), cardinalidades (`1:1`, `1:N`, `N:M`) y reglas de negocio.
3. [03. Diagrama MER y Modelo Relacional](docs/fase1/03_mer_y_modelo_relacional.md) — Diagrama Entidad-Relación en Mermaid, esquema relacional, restricciones de integridad e índices para PostgreSQL.
4. [04. Diccionario de datos](docs/fase1/04_diccionario_de_datos.md) — Especificación detallada de tablas, columnas, tipos de dato, tamaños, nulabilidad, restricciones y claves (`PK`/`FK`/`UK`).
5. [05. Normalización (1FN–3FN) y elección de SGBD](docs/fase1/05_normalizacion_y_sgbd.md) — Aplicación y justificación de Primera, Segunda y Tercera Forma Normal, decisiones de diseño y sustentación de **PostgreSQL**.

---

## Estructura del repositorio

```text
sistema_gestion_academica/
├── main.py
├── README.md
├── app/
│   ├── gestion_academica.py
│   ├── interfaces/
│   ├── modelos/
│   ├── repositorios/
│   └── servicios/
└── docs/
    └── fase1/
        ├── 01_analisis_sistema_actual.md
        ├── 02_entidades_y_relaciones.md
        ├── 03_mer_y_modelo_relacional.md
        ├── 04_diccionario_de_datos.md
        └── 05_normalizacion_y_sgbd.md
```
