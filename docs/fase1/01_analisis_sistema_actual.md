# 1. Análisis del Sistema de Gestión Académica Actual

## 1.1 Descripción general

El aplicativo actual es una **aplicación de consola en Python (3.10+)** sin frameworks externos, diseñada bajo el paradigma de **Programación Orientada a Objetos (POO)** y aplicando los principios **SOLID** junto con el patrón **Facade** (`GestionAcademica`) y el patrón **Repository** (`Repositorio` / `RepositorioMemoria`).

Su propósito es administrar profesores, aprendices, cursos (de formación titulada y complementaria), inscripciones, calificaciones e informes académicos. Actualmente utiliza **persistencia temporal en memoria** (listas de Python dentro de cada repositorio), por lo que toda la información se pierde al finalizar la ejecución.

---

## 1.2 Arquitectura actual del proyecto

```text
sistema_gestion_academica/
├── main.py                              # Interfaz de consola (menús interactivos)
└── app/
    ├── gestion_academica.py             # Facade que coordina servicios y repositorios
    ├── interfaces/
    │   ├── calculable.py                # Contrato ISP para cálculo de promedios
    │   └── repositorio.py               # Contrato genérico DIP para almacenamiento
    ├── modelos/
    │   ├── persona.py                   # Clase abstracta base Persona
    │   ├── profesor.py                  # Subclase Profesor(Persona)
    │   ├── aprendiz.py                  # Subclase Aprendiz(Persona)
    │   ├── curso.py                     # Curso, ModalidadCurso, FormacionTitulada, FormacionComplementaria
    │   ├── inscripcion.py               # Entidad asociativa Inscripcion(Calculable)
    │   └── calificacion.py              # Entidad Calificacion(Calculable)
    ├── repositorios/
    │   ├── repositorio_memoria.py       # Implementación genérica en memoria (listas)
    │   ├── repositorio_profesores.py    # Clave en memoria: documento
    │   ├── repositorio_aprendices.py    # Clave en memoria: documento
    │   ├── repositorio_cursos.py        # Clave en memoria: código del curso
    │   └── repositorio_inscripciones.py # Clave compuesta: "{documento}-{codigo_curso}"
    └── servicios/
        ├── servicio_profesores.py       # Lógica de negocio de profesores
        ├── servicio_aprendices.py       # Lógica de negocio de aprendices
        ├── servicio_cursos.py           # Lógica de negocio de cursos
        ├── servicio_inscripciones.py    # Lógica de negocio de inscripciones
        ├── servicio_calificaciones.py   # Lógica de negocio de calificaciones
        └── servicio_informes.py         # Generación de informes por curso y aprendiz
```

---

## 1.3 Clases existentes, atributos, métodos y responsabilidades

### Capa de Interfaces (`app/interfaces/`)

| Clase | Tipo | Responsabilidad | Métodos |
|---|---|---|---|
| `Calculable` | Clase abstracta (`ABC`) | Contrato (ISP) para entidades que calculan promedios. | `calcular_promedio() -> float` |
| `Repositorio[T]` | Clase abstracta genérica (`ABC, Generic[T]`) | Contrato (DIP) de persistencia desacoplada de la implementación. | `guardar(entidad)`, `obtener_por_id(id_entidad)`, `listar()`, `eliminar(id_entidad)` |

### Capa de Modelos (`app/modelos/`)

| Clase | Herencia / Interfaz | Atributos privados | Métodos principales | Validaciones y reglas de negocio |
|---|---|---|---|---|
| `Persona` | `ABC` | `__nombre: str`, `__documento: str`, `__edad: int` | Getters/setters de nombre, documento y edad; abstractos `mostrar_informacion()`, `obtener_rol()` | Nombre con al menos 3 caracteres; documento solo dígitos; edad entre `0` y `120`. |
| `Profesor` | `Persona` | `__profesion: str`, `__codigo: str`, `__especialidad: str`, `__cursos_asignados: list` | Getters/setters, `asignar_curso(curso)`, `get_cursos_asignados()`, `mostrar_informacion()`, `obtener_rol()` | Profesión, código y especialidad con al menos 3 caracteres; evita duplicar el mismo curso en `__cursos_asignados`. |
| `Aprendiz` | `Persona` | `__email: str`, `__telefono: str` | Getters/setters, `mostrar_informacion()`, `obtener_rol()` | Email debe contener `@` y `.`; teléfono solo dígitos. |
| `ModalidadCurso` | `ABC` | — | Abstractos `descripcion_modalidad()`, `get_nombre_modalidad()` | Aplica OCP: permite agregar nuevas modalidades sin modificar `Curso`. |
| `FormacionTitulada` | `ModalidadCurso` | — | `descripcion_modalidad()` (`"Formación Titulada"`), `get_nombre_modalidad()` (`"Titulada"`) | Representa la modalidad titulada. |
| `FormacionComplementaria` | `ModalidadCurso` | — | `descripcion_modalidad()` (`"Formación Complementaria"`), `get_nombre_modalidad()` (`"Complementaria"`) | Representa la modalidad complementaria. |
| `Curso` | — | `__codigo: str`, `__nombre: str`, `__descripcion: str`, `__duracion_horas: int`, `__modalidad: ModalidadCurso`, `__profesor: Profesor \| None`, `__inscripciones: list` | Getters, `asignar_profesor(profesor)`, `agregar_inscripcion(inscripcion)`, `mostrar_informacion()` | Código y nombre obligatorios; `duracion_horas > 0`. Al asignar profesor actualiza también la lista del profesor. |
| `Inscripcion` | `Calculable` | `__aprendiz: Aprendiz`, `__curso: Curso`, `__fecha: str`, `__estado: str` (por defecto `"Activa"`), `__calificaciones: list[Calificacion]` | Getters, `set_estado()`, `agregar_calificacion()`, `modificar_calificacion(indice, nueva_nota)`, `calcular_promedio()`, `aprobo()`, `estado_academico()`, `mostrar_informacion()` | `NOTA_APROBACION = 3.0`, `MIN_CALIFICACIONES = 3`. Si tiene menos de 3 notas, el estado académico es `"Pendiente (mínimo 3 notas)"`; de lo contrario `"Aprobado"` o `"Reprobado"`. |
| `Calificacion` | `Calculable` | `__nota: float`, `__descripcion: str` | `set_nota()`, `get_nota()`, `get_descripcion()`, `calcular_promedio()` | `NOTA_MIN = 0.0`, `NOTA_MAX = 5.0`. La nota debe ser numérica y se redondea a 2 decimales. |

### Capa de Repositorios (`app/repositorios/`)

| Clase | Herencia | Identificador usado en memoria (`id_getter`) |
|---|---|---|
| `RepositorioMemoria[T]` | `Repositorio[T]` | Configurable por constructor (por defecto `e.get_documento()`). Almacena objetos en `self._items: List[T]`. |
| `RepositorioProfesores` | `RepositorioMemoria[Profesor]` | `p.get_documento()` |
| `RepositorioAprendices` | `RepositorioMemoria[Aprendiz]` | `a.get_documento()` |
| `RepositorioCursos` | `RepositorioMemoria[Curso]` | `c.get_codigo()` |
| `RepositorioInscripciones` | `RepositorioMemoria[Inscripcion]` | `f"{i.get_aprendiz().get_documento()}-{i.get_curso().get_codigo()}"` |

### Capa de Servicios y Coordinación (`app/servicios/`, `app/gestion_academica.py`)

| Clase | Dependencias | Responsabilidad y operaciones |
|---|---|---|
| `ServicioProfesores` | `Repositorio[Profesor]` | `registrar()` (valida documento único), `listar()`, `buscar_por_documento()`. |
| `ServicioAprendices` | `Repositorio[Aprendiz]` | `registrar()` (valida documento único), `listar()`, `buscar_por_documento()`. |
| `ServicioCursos` | `Repositorio[Curso]` | `registrar()` (valida código único), `listar()`, `buscar_por_codigo()`. |
| `ServicioInscripciones` | `Repositorio[Inscripcion]` | `inscribir()` (fecha ISO actual por defecto, impide inscripción duplicada del mismo aprendiz en el mismo curso, vincula la inscripción al curso), `listar()`, `cursos_de_aprendiz()`, `aprendices_de_curso()`, `buscar_inscripcion()`. |
| `ServicioCalificaciones` | `ServicioInscripciones` | `registrar()`, `modificar()` (por índice de lista), `consultar()` (retorna notas, promedio y estado académico). |
| `ServicioInformes` | `ServicioInscripciones` | `informe_curso(curso)` e `informe_aprendiz(aprendiz)`. |
| `GestionAcademica` | Todos los servicios y repositorios | Fachada central instanciada en `main.py`. |

---

## 1.4 Relaciones entre objetos en memoria

1. **Herencia (`Persona` → `Profesor`, `Aprendiz`):** Tanto profesores como aprendices comparten `nombre`, `documento` y `edad`, diferenciándose por sus atributos específicos.
2. **Asociación `Curso` → `ModalidadCurso`:** Cada curso posee una instancia de modalidad (`FormacionTitulada` o `FormacionComplementaria`).
3. **Asociación bidireccional `Profesor` ↔ `Curso`:** Un profesor puede tener varios cursos asignados (`__cursos_asignados`); un curso tiene un único profesor responsable (`__profesor`, opcional al crear el curso).
4. **Asociación muchos a muchos resuelta por `Inscripcion`:** Un aprendiz puede inscribirse en múltiples cursos y un curso puede tener múltiples aprendices. `Inscripcion` conecta exactamente un `Aprendiz` con un `Curso` (sin duplicados para el mismo par aprendiz-curso).
5. **Composición `Inscripcion` → `Calificacion`:** Las calificaciones existen únicamente dentro de una inscripción (`__calificaciones`) y no tienen repositorio propio en el diseño actual.

---

## 1.5 Almacenamiento temporal y limitaciones detectadas

En la implementación actual, `RepositorioMemoria` guarda todas las instancias en listas de Python (`self._items`). Esto genera las siguientes limitaciones:

- **Volatilidad:** Al cerrar `main.py`, todos los registros desaparecen.
- **Ausencia de integridad referencial y restricciones a nivel de datos:** Las validaciones (unicidad de documento, código de profesor, código de curso, email, rango de notas, no duplicidad de inscripciones) dependen exclusivamente del código en ejecución.
- **Vacíos detectados en el código actual que la BD corregirá:**
  - `ServicioProfesores` valida unicidad por `documento`, pero no por `codigo` de profesor.
  - `ServicioAprendices` valida unicidad por `documento`, pero no por `email`.
  - Una misma persona (mismo `documento`) podría registrarse por separado como profesor y aprendiz con datos inconsistentes si no existe una tabla común `personas`.
  - Las calificaciones se modifican por posición en lista (`indice`), lo cual es frágil frente a concurrencia o eliminaciones; en base de datos cada calificación tendrá su propio identificador único (`id_calificacion`).
  - El menú de consola no expone cambio de estado de inscripción ni eliminación, aunque el modelo y el repositorio contemplan `set_estado()` y `eliminar()`.
- **Acoplamiento a consola:** No existe acceso concurrente ni exposición para clientes externos (web, móvil o integraciones vía API REST).

---

## 1.6 Operaciones que realizan los usuarios (`main.py`)

| Módulo | Operaciones disponibles actualmente |
|---|---|
| **Profesores** | Registrar profesor, listar profesores, buscar por documento, consultar cursos asignados. |
| **Aprendices** | Registrar aprendiz, listar aprendices, buscar por documento. |
| **Cursos** | Registrar curso (eligiendo modalidad Titulada o Complementaria), listar cursos, asignar profesor a un curso. |
| **Inscripciones** | Inscribir aprendiz en un curso, listar inscripciones, consultar cursos de un aprendiz, consultar aprendices de un curso. |
| **Calificaciones** | Registrar nota (`0.0` a `5.0`), modificar nota por índice, consultar notas, promedio y estado académico. |
| **Informes académicos** | Generar informe de rendimiento por curso e informe de rendimiento por aprendiz. |
