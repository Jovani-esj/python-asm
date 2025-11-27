# src/machine_codegen.py (Generación de Código Máquina - x86-64/NASM)
from src.generators.base_generator import BaseCodeGenerator
from src.generators.generator_problem1 import Problem1Generator
from src.generators.generator_problem2 import Problem2Generator
from src.generators.generator_problem3 import Problem3Generator
from src.generators.generator_problem4 import Problem4Generator

def generate_machine_code(intermediate_code, problem_id=None):
    """
    Función principal para generar el código máquina (x86-64/NASM).
    Selecciona el generador adecuado según el problem_id.
    """
    generator = None
    
    # Mapeo de IDs de problemas a sus clases generadoras
    # Asegúrate de que estos strings coincidan con los valores en translator_gui.py
    if problem_id == "Problema 1: Promedio":
        generator = Problem1Generator()
    elif problem_id == "Problema 2: Inventario":
        generator = Problem2Generator()
    elif problem_id == "Problema 3: Cadenas":
        generator = Problem3Generator()
    elif problem_id == "Problema 4: Factorial":
        generator = Problem4Generator()
    else:
        # Fallback al generador base si no se selecciona problema o es desconocido
        generator = BaseCodeGenerator()
        
    return generator.generate_x86_code(intermediate_code)