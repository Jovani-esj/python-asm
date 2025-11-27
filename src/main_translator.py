# src/main_translator.py
import ast
from src.parser import parse
from src.intermediate_codegen import generate_intermediate_code
from src.machine_codegen import generate_machine_code # Importa la función que ahora genera Ensamblador x86/NASM

def translate(python_code, problem_id=None):
    """
    Controlador principal que ejecuta la traducción completa.
    
    Toma el código Python, genera el AST, lo traduce a Código Intermedio (TAC), 
    y finalmente a Código Máquina (Ensamblador x86/NASM).
    
    Args:
        python_code (str): El código Python de entrada.
        problem_id (str, optional): Identificador del problema seleccionado.
        
    Returns:
        tuple: (intermediate_code_str, machine_code_str)
    """
    try:
        # 1. Análisis Sintáctico (Parser) -> AST
        # Utiliza el módulo AST de Python para obtener la estructura del código.
        ast_tree = parse(python_code)
        
        # 2. Generación de Código Intermedio (IR)
        # intermediate_code_list contiene las instrucciones TAC
        intermediate_code_list = generate_intermediate_code(ast_tree)
        intermediate_code_str = "\n".join(intermediate_code_list)
        
        # 3. Generación de Código Máquina (x86/NASM)
        # Se alimenta con la lista de TAC y devuelve un string de Ensamblador compatible con NASM.
        machine_code_str = generate_machine_code(intermediate_code_list, problem_id)
        
        return intermediate_code_str, machine_code_str
        
    except SyntaxError as e:
        return f"Error Sintáctico:\n{e}", "--- TRADUCCIÓN FALLIDA ---"
    except Exception as e:
        # Captura errores de lógica de traducción (ej. falta de registros)
        return f"Error en la traducción:\n{e}", "--- TRADUCCIÓN FALLIDA ---"