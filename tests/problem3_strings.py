# Problema 3: Sistema de Procesamiento de Cadenas
# Invierte una cadena dada.

def invertir_cadena(s):
    # En Python usamos slicing, pero el traductor usará una implementación nativa en ensamblador
    return s[::-1]

entrada = "Hola Mundo"
print("Original:")
print(entrada)

salida = invertir_cadena(entrada)
print("Invertida:")
print(salida)
