# Problema 2: Sistema de Inventario
# Simula la gestión de stock de un producto.

def verificar_stock(cantidad, minimo):
    if cantidad < minimo:
        print("Alerta: Stock bajo")
        return 0 # Indica alerta
    else:
        print("Stock suficiente")
        return 1 # Indica OK

def actualizar_stock(actual, venta):
    nuevo_stock = actual - venta
    return nuevo_stock

# Datos del producto (Simulación de Struct)
prod_id = 101
prod_cantidad = 50
prod_minimo = 10

# Operación de venta
venta_cantidad = 45
prod_cantidad = actualizar_stock(prod_cantidad, venta_cantidad)

print("Stock actual:")
print(prod_cantidad)

# Verificación
estado = verificar_stock(prod_cantidad, prod_minimo)
