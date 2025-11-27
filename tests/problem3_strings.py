# Problema 3: Sistema de Procesamiento de Cadenas
# Concatena mensajes y verifica contenido.

def generar_mensaje(nombre, estado):
    # Nota: La concatenación simple se traduce mejor
    saludo = "Usuario: "
    mensaje = saludo + nombre
    return mensaje

usuario = "Admin"
status = "Activo"

resultado = generar_mensaje(usuario, status)
print(resultado)

if status == "Activo":
    print("Acceso concedido")
else:
    print("Acceso denegado")
