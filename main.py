import sys
from app.gestion_academica import GestionAcademica
from app.modelos.curso import Curso, FormacionTitulada, FormacionComplementaria

try:
    g = GestionAcademica()
except Exception as e:
    print(f"\n[ERROR DE CONEXIÓN] No se pudo iniciar el sistema con PostgreSQL:\n  {e}")
    print("\nPasos para habilitar persistencia permanente:")
    print("  1. Instala PostgreSQL y crea la base de datos 'sistema_gestion_academica'.")
    print("  2. Instala las dependencias: pip install -r requirements.txt")
    print("  3. Copia .env.example a .env y configura PGUSER y PGPASSWORD.")
    print("  (Para ejecutar temporalmente en memoria: define STORAGE_BACKEND=memoria en .env)\n")
    sys.exit(1)


def pedir(msg: str, tipo=str):
    while True:
        try:
            return tipo(input(msg))
        except ValueError:
            print("  Entrada inválida, intenta de nuevo.")


def menu_principal():
    while True:
        print("""
╔════════════════════════════════════════╗
║   SISTEMA DE GESTIÓN ACADÉMICA         ║
╠════════════════════════════════════════╣
║ 1. Profesores                          ║
║ 2. Aprendices                          ║
║ 3. Cursos                              ║
║ 4. Inscripciones                       ║
║ 5. Calificaciones                      ║
║ 6. Informes académicos                 ║
║ 0. Salir                               ║
╚════════════════════════════════════════╝""")
        op = input("Opción: ").strip()
        if op == "1":
            menu_profesores()
        elif op == "2":
            menu_aprendices()
        elif op == "3":
            menu_cursos()
        elif op == "4":
            menu_inscripciones()
        elif op == "5":
            menu_calificaciones()
        elif op == "6":
            menu_informes()
        elif op == "0":
            print("Hasta pronto.")
            break
        else:
            print("Opción inválida.")


def menu_profesores():
    while True:
        print("\n--- PROFESORES ---")
        print("1. Registrar\n2. Listar\n3. Buscar por documento\n4. Consultar cursos asignados\n0. Volver")
        op = input("Opción: ").strip()
        try:
            if op == "1":
                p = g.profesores.registrar(
                    pedir("Nombre: "),
                    pedir("Documento: "),
                    pedir("Edad: ", int),
                    pedir("Profesión: "),
                    pedir("Código: "),
                    pedir("Especialidad: ")
                )
                print(f"✔ Registrado: {p.mostrar_informacion()}")
            elif op == "2":
                profesores = g.profesores.listar()
                if not profesores:
                    print("  (No hay profesores registrados)")
                for p in profesores:
                    print("  " + p.mostrar_informacion())
            elif op == "3":
                p = g.profesores.buscar_por_documento(pedir("Documento: "))
                print("  " + (p.mostrar_informacion() if p else "No encontrado."))
            elif op == "4":
                p = g.profesores.buscar_por_documento(pedir("Documento del profesor: "))
                if not p:
                    print("  Profesor no encontrado.")
                else:
                    cursos = p.get_cursos_asignados()
                    if not cursos:
                        print("  (Este profesor no tiene cursos asignados)")
                    for c in cursos:
                        print("  " + c.mostrar_informacion())
            elif op == "0":
                break
        except Exception as e:
            print(f"  Error: {e}")


def menu_aprendices():
    while True:
        print("\n--- APRENDICES ---")
        print("1. Registrar\n2. Listar\n3. Buscar por documento\n0. Volver")
        op = input("Opción: ").strip()
        try:
            if op == "1":
                a = g.aprendices.registrar(
                    pedir("Nombre: "),
                    pedir("Documento: "),
                    pedir("Edad: ", int),
                    pedir("Email: "),
                    pedir("Teléfono: ")
                )
                print(f"✔ Registrado: {a.mostrar_informacion()}")
            elif op == "2":
                aprendices = g.aprendices.listar()
                if not aprendices:
                    print("  (No hay aprendices registrados)")
                for a in aprendices:
                    print("  " + a.mostrar_informacion())
            elif op == "3":
                a = g.aprendices.buscar_por_documento(pedir("Documento: "))
                print("  " + (a.mostrar_informacion() if a else "No encontrado."))
            elif op == "0":
                break
        except Exception as e:
            print(f"  Error: {e}")


def menu_cursos():
    while True:
        print("\n--- CURSOS ---")
        print("1. Registrar\n2. Listar\n3. Asignar profesor\n0. Volver")
        op = input("Opción: ").strip()
        try:
            if op == "1":
                modal = pedir("Modalidad (1=Titulada, 2=Complementaria): ")
                if modal == "1":
                    mod = FormacionTitulada()
                elif modal == "2":
                    mod = FormacionComplementaria()
                else:
                    print("  Modalidad inválida.")
                    continue
                curso = Curso(
                    pedir("Código: "),
                    pedir("Nombre: "),
                    pedir("Descripción: "),
                    pedir("Duración horas: ", int),
                    mod
                )
                g.cursos.registrar(curso)
                print("✔ Curso registrado.")
            elif op == "2":
                cursos = g.cursos.listar()
                if not cursos:
                    print("  (No hay cursos registrados)")
                for c in cursos:
                    print("  " + c.mostrar_informacion())
            elif op == "3":
                c = g.cursos.buscar_por_codigo(pedir("Código curso: "))
                p = g.profesores.buscar_por_documento(pedir("Documento profesor: "))
                if not c or not p:
                    print("  Curso o profesor no encontrado.")
                else:
                    g.cursos.asignar_profesor(c, p)
                    print("✔ Profesor asignado.")
            elif op == "0":
                break
        except Exception as e:
            print(f"  Error: {e}")


def menu_inscripciones():
    while True:
        print("\n--- INSCRIPCIONES ---")
        print("1. Inscribir aprendiz\n2. Listar inscripciones\n3. Cursos de un aprendiz\n4. Aprendices de un curso\n5. Cambiar estado de inscripción\n0. Volver")
        op = input("Opción: ").strip()
        try:
            if op == "1":
                a = g.aprendices.buscar_por_documento(pedir("Documento aprendiz: "))
                c = g.cursos.buscar_por_codigo(pedir("Código curso: "))
                if not a or not c:
                    print("  Aprendiz o curso no encontrado.")
                    continue
                g.inscripciones.inscribir(a, c)
                print("✔ Inscripción creada.")
            elif op == "2":
                inscripciones = g.inscripciones.listar()
                if not inscripciones:
                    print("  (No hay inscripciones registradas)")
                for i in inscripciones:
                    print("  " + i.mostrar_informacion())
            elif op == "3":
                a = g.aprendices.buscar_por_documento(pedir("Documento aprendiz: "))
                if not a:
                    print("  Aprendiz no encontrado.")
                else:
                    for c in g.inscripciones.cursos_de_aprendiz(a):
                        print("  " + c.mostrar_informacion())
            elif op == "4":
                c = g.cursos.buscar_por_codigo(pedir("Código curso: "))
                if not c:
                    print("  Curso no encontrado.")
                else:
                    for a in g.inscripciones.aprendices_de_curso(c):
                        print("  " + a.mostrar_informacion())
            elif op == "5":
                a = g.aprendices.buscar_por_documento(pedir("Documento aprendiz: "))
                c = g.cursos.buscar_por_codigo(pedir("Código curso: "))
                if not a or not c:
                    print("  Aprendiz o curso no encontrado.")
                    continue
                nuevo_estado = pedir("Nuevo estado (Activa/Finalizada/Cancelada/Retirada): ").strip()
                g.inscripciones.cambiar_estado(a, c, nuevo_estado)
                print("✔ Estado de inscripción actualizado.")
            elif op == "0":
                break
        except Exception as e:
            print(f"  Error: {e}")


def menu_calificaciones():
    while True:
        print("\n--- CALIFICACIONES ---")
        print("1. Registrar nota\n2. Modificar nota\n3. Consultar notas y promedio\n0. Volver")
        op = input("Opción: ").strip()
        try:
            if op == "1":
                a = g.aprendices.buscar_por_documento(pedir("Documento aprendiz: "))
                c = g.cursos.buscar_por_codigo(pedir("Código curso: "))
                if not a or not c:
                    print("  Aprendiz o curso no encontrado.")
                    continue
                nota = pedir("Nota (0.0 - 5.0): ", float)
                g.calificaciones.registrar(a, c, nota)
                print("✔ Nota registrada.")
            elif op == "2":
                a = g.aprendices.buscar_por_documento(pedir("Documento aprendiz: "))
                c = g.cursos.buscar_por_codigo(pedir("Código curso: "))
                if not a or not c:
                    print("  Aprendiz o curso no encontrado.")
                    continue
                datos = g.calificaciones.consultar(a, c)
                if not datos["calificaciones"]:
                    print("  No hay notas registradas para modificar.")
                    continue
                for idx_actual, val in enumerate(datos["calificaciones"]):
                    print(f"    [{idx_actual}] -> {val}")
                idx = pedir("Índice de la nota a modificar: ", int)
                nueva = pedir("Nueva nota (0.0 - 5.0): ", float)
                g.calificaciones.modificar(a, c, idx, nueva)
                print("✔ Nota modificada.")
            elif op == "3":
                a = g.aprendices.buscar_por_documento(pedir("Documento aprendiz: "))
                c = g.cursos.buscar_por_codigo(pedir("Código curso: "))
                if not a or not c:
                    print("  Aprendiz o curso no encontrado.")
                    continue
                r = g.calificaciones.consultar(a, c)
                print(f"  Notas: {r['calificaciones']}")
                print(f"  Promedio: {r['promedio']:.2f}")
                print(f"  Estado: {r['estado']}")
            elif op == "0":
                break
        except Exception as e:
            print(f"  Error: {e}")


def menu_informes():
    while True:
        print("\n--- INFORMES ACADÉMICOS ---")
        print("1. Informe por curso\n2. Informe por aprendiz\n0. Volver")
        op = input("Opción: ").strip()
        try:
            if op == "1":
                c = g.cursos.buscar_por_codigo(pedir("Código curso: "))
                print(g.informes.informe_curso(c) if c else "  Curso no encontrado.")
            elif op == "2":
                a = g.aprendices.buscar_por_documento(pedir("Documento aprendiz: "))
                print(g.informes.informe_aprendiz(a) if a else "  Aprendiz no encontrado.")
            elif op == "0":
                break
        except Exception as e:
            print(f"  Error: {e}")


if __name__ == "__main__":
    menu_principal()