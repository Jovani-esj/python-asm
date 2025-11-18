def factorial(n):
    # Problema 4: Factorial con Recursión
    if n == 0:
        return 1
    else:
        # Nota: La llamada recursiva es compleja de traducir en este ejemplo básico.
        return n * factorial(n - 1) 

# Bloque principal para la prueba
x = 5
result = factorial(x)
print(result)