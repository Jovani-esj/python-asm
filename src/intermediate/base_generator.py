# src/intermediate/base_generator.py
import ast

class BaseGenerator:
    def __init__(self):
        self.intermediate_code = []
        self.temp_count = 0
        self.label_count = 0
        self.symbol_table = {}
        self.current_problem = "generic"

    def new_temp(self):
        name = f"t{self.temp_count}"
        self.temp_count += 1
        return name

    def new_label(self, prefix='L'):
        name = f"{prefix}{self.label_count}"
        self.label_count += 1
        return name
        
    def emit(self, operation, arg1=None, arg2=None, result=None):
        self.intermediate_code.append(f"{operation}\t{arg1 or ''}\t{arg2 or ''}\t{result or ''}")

    def visit_Module(self, node):
        for stmt in node.body:
            self.visit(stmt)
        return self.intermediate_code

    def visit(self, node):
        """Método de visita genérico"""
        method_name = 'visit_' + node.__class__.__name__
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        """Visitador por defecto para nodos no manejados"""
        for field, value in ast.iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, ast.AST):
                        self.visit(item)
            elif isinstance(value, ast.AST):
                self.visit(value)
        return None