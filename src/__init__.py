# src/__init__.py
"""
PyCodeTranslate - Traductor de Python a Código Máquina
"""

__version__ = "1.0.0"
__author__ = "Tu Nombre"

from .main_translator import translate
from .parser import parse
from .lexer import lex
from .intermediate_codegen import generate_intermediate_code
from .machine_codegen import generate_machine_code

__all__ = [
    'translate',
    'parse', 
    'lex',
    'generate_intermediate_code',
    'generate_machine_code'
]