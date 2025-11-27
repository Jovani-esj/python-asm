# Problema 1: Sistema de Gestión de Estudiantes
# Genera un reporte de calificaciones para un estudiante.

def generar_reporte(nombre, n1, n2, n3):
    print("Estudiante:")
    print(nombre)
    
    print("Calificaciones:")
    print(n1)
    print(n2)
    print(n3)
    
    suma = n1 + n2 + n3
    promedio = suma / 3
    
    print("Promedio:")
    print(promedio)
    
    if promedio >= 60:
        print("Estado: Aprobado")
    else:
        print("Estado: Reprobado")

# Datos del estudiante
estudiante = "Juan Perez"
c1 = 85
c2 = 90
c3 = 75

# Generar reporte
generar_reporte(estudiante, c1, c2, c3)
