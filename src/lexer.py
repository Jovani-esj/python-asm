# src/lexer.py
import re

# Definición de tokens para un subconjunto básico de Python
TOKEN_SPECIFICATIONS = [
    ('NUMBER', r'\d+(\.\d*)?'),  # Números enteros o flotantes
    ('ASSIGN', r'='),            # Operador de asignación
    ('OP', r'[+\-*/]'),          # Operadores aritméticos
    ('KEYWORD', r'\b(def|if|else|return)\b'), # Palabras clave
    ('ID', r'[a-zA-Z_]\w*'),     # Identificadores (variables, funciones)
    ('LPAREN', r'\('),           # Paréntesis izquierdo
    ('RPAREN', r'\)'),           # Paréntesis derecho
    ('COLON', r':'),             # Dos puntos (ej. después de if/def)
    ('NEWLINE', r'\n'),          # Nueva línea (para estructura de bloques simple)
    ('SKIP', r'[ \t]+'),         # Espacios y tabulaciones (saltar)
    ('MISMATCH', r'.'),          # Cualquier otro carácter (error)
]

class Token:
    def __init__(self, type, value=None):
        self.type = type
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)})"

def lex(code):
    """Genera una lista de tokens a partir del código fuente."""
    tokens = []
    # Compilamos todas las expresiones regulares en un solo patrón
    token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPECIFICATIONS)
    
    # Flags: re.DOTALL (hace que . coincida con cualquier carácter, incluido \n)
    for mo in re.finditer(token_regex, code):
        kind = mo.lastgroup
        value = mo.group(kind)
        
        if kind == 'SKIP' or kind == 'NEWLINE':
            continue
        elif kind == 'MISMATCH':
            raise ValueError(f"Error Léxico: Carácter inesperado '{value}' en posición {mo.start()}")
        else:
            # Los tokens ID y KEYWORD podrían mezclarse, esto los distingue
            if kind == 'ID':
                if value in ['def', 'if', 'else', 'return']:
                    kind = 'KEYWORD'
            
            # Almacenamos el token
            tokens.append(Token(kind, value))
            
    return tokens

# Ejemplo de uso (opcional, puedes borrarlo para producción)
# code_example = "def fact(n):\n if n == 0:\n  return 1\n else:\n  return n * fact(n - 1)"
# print(lex(code_example))