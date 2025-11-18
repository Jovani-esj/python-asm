# src/parser.py
import ast

def parse(code):
    """
    Toma el código fuente y genera el Árbol de Sintaxis Abstracta (AST) de Python.
    
    El AST es la representación estructurada que usaremos para generar el código intermedio.
    """
    try:
        # ast.parse() genera el AST del código fuente
        tree = ast.parse(code)
        # Opcional: ast.dump(tree) es útil para depuración.
        return tree
    except SyntaxError as e:
        raise SyntaxError(f"Error Sintáctico en el código Python: {e}")

# Ejemplo de uso (para entender qué devuelve)
# code_example = "a = 1 + 2"
# tree = parse(code_example)
# print(ast.dump(tree, indent=4))