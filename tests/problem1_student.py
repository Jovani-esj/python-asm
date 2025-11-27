# Problema 1: Sistema de Gestión de Estudiantes
# Calcula el promedio de 3 calificaciones y determina si el estudiante aprueba.

def calcular_promedio(n1, n2, n3):
    suma = n1 + n2 + n3
    prom = suma / 3
    return prom

def verificar_aprobacion(promedio):
    if promedio >= 60:
        print("Aprobado")
    else:
        print("Reprobado")

# Datos del estudiante
calificacion1 = 85
calificacion2 = 90
calificacion3 = 75

# Procesamiento
promedio_final = calcular_promedio(calificacion1, calificacion2, calificacion3)
print("Promedio final:")
print(promedio_final)
verificar_aprobacion(promedio_final)
