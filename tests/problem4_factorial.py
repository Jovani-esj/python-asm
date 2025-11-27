# Problema 4: Cálculo de Factorial con Recursión
# Calcula el factorial de un número de forma recursiva.

def factorial(n):
    if n == 0:
        return 1
    else:
        return n * factorial(n - 1)

numero = 5
resultado = factorial(numero)

print("El factorial es:")
print(resultado)