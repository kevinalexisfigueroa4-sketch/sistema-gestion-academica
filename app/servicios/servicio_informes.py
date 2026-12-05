class ServicioInformes:
    """SRP: únicamente genera reportes académicos."""

    def __init__(self, servicio_inscripciones):
        self.__inscripciones = servicio_inscripciones

    def informe_curso(self, curso) -> str:
        lineas = [f"=== Informe del curso: {curso.get_nombre()} ({curso.get_codigo()}) ==="]
        for insc in self.__inscripciones.inscripciones_de_curso(curso):
            lineas.append(
                f"  - {insc.get_aprendiz().get_nombre()}: "
                f"Promedio {insc.calcular_promedio():.2f} -> {insc.estado_academico()}"
            )
        if len(lineas) == 1:
            lineas.append("  (Sin inscripciones)")
        return "\n".join(lineas)

    def informe_aprendiz(self, aprendiz) -> str:
        lineas = [f"=== Informe del aprendiz: {aprendiz.get_nombre()} ==="]
        cursos = self.__inscripciones.cursos_de_aprendiz(aprendiz)
        if not cursos:
            lineas.append("  (Sin cursos inscritos)")
        for curso in cursos:
            insc = self.__inscripciones.buscar_inscripcion(aprendiz, curso)
            lineas.append(
                f"  - {curso.get_nombre()}: Promedio {insc.calcular_promedio():.2f} "
                f"-> {insc.estado_academico()}"
            )
        return "\n".join(lineas)