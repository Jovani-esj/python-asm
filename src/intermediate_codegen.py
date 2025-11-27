# src/intermediate_codegen.py
import ast

class IntermediateCodeGenerator(ast.NodeVisitor):
    def __init__(self):
        self.intermediate_code = []
        self.temp_count = 0
        self.label_count = 0
        self.symbol_table = {}
        
    def new_temp(self):
        """Genera una nueva variable temporal (ej. t0, t1, ...)"""
        name = f"t{self.temp_count}"
        self.temp_count += 1
        return name

    def new_label(self, prefix='L'):
        """Genera una nueva etiqueta (ej. L0, L1, ...)"""
        name = f"{prefix}{self.label_count}"
        self.label_count += 1
        return name
        
    def emit(self, operation, arg1=None, arg2=None, result=None):
        """Añade una instrucción de código de tres direcciones (TAC)"""
        self.intermediate_code.append(f"{operation}\t{arg1 or ''}\t{arg2 or ''}\t{result or ''}")

    # --- Métodos de visita para Nodos AST ---

    def visit_Module(self, node):
        """Nodo raíz del AST."""
        for stmt in node.body:
            self.visit(stmt)
        return self.intermediate_code

    def visit_Assign(self, node):
        """Maneja asignaciones como 'a = expr'"""
        target = node.targets[0].id
        value_result = self.visit(node.value)
        self.emit("ASSIGN", value_result, None, target)
        
    def visit_BinOp(self, node):
        """Maneja operaciones binarias como 'a + b'"""
        left_result = self.visit(node.left)
        right_result = self.visit(node.right)
        op_symbol = {
            ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.Div: '/'
        }.get(type(node.op))
        
        temp = self.new_temp()
        self.emit(op_symbol, left_result, right_result, temp)
        return temp

    def visit_Constant(self, node):
        """Maneja constantes literales (números y strings)"""
        if isinstance(node.value, str):
            return f'"{node.value}"'
        return str(node.value)

    def visit_Num(self, node):
        return str(node.n)

    def visit_Str(self, node):
        return f'"{node.s}"'

    def visit_NameConstant(self, node):
        return str(node.value)

    def visit_Name(self, node):
        """Maneja referencias a variables"""
        return node.id

    # --- Implementación para el Problema 4 (Recursión/Factorial) ---

    def visit_FunctionDef(self, node):
        """Define una función (cabecera)"""
        self.emit("FUNC_START", node.name)
        for arg in node.args.args:
            self.emit("PARAM", arg.arg)
        for stmt in node.body:
            self.visit(stmt)
        self.emit("FUNC_END", node.name)

    def visit_If(self, node):
        """Maneja estructuras 'if'"""
        end_label = self.new_label("IF_END")
        else_label = self.new_label("ELSE")
        
        test_result = self.visit(node.test)
        
        # JUMP_IF_FALSE test_result ELSE_LABEL
        self.emit("JUMP_IF_FALSE", test_result, else_label)
        
        # Código del IF (body)
        for stmt in node.body:
            self.visit(stmt)
        self.emit("JUMP", end_label)
        
        # Código del ELSE
        self.emit("LABEL", else_label)
        for stmt in node.orelse:
            self.visit(stmt)
            
        # Fin del IF/ELSE
        self.emit("LABEL", end_label)
        
    def visit_Compare(self, node):
        """Maneja comparaciones como 'n == 0'"""
        left = self.visit(node.left)
        right = self.visit(node.comparators[0])
        op_symbol = {
            ast.Eq: '==', ast.NotEq: '!=', ast.Lt: '<', ast.Gt: '>'
        }.get(type(node.ops[0]))
        
        temp_cond = self.new_temp()
        self.emit("COMPARE", left, right, temp_cond)
        self.emit("OP_CODE", op_symbol, None, temp_cond)
        return temp_cond

    def visit_Return(self, node):
        """Maneja 'return expr'"""
        value_result = self.visit(node.value)
        self.emit("RETURN", value_result)

    def visit_Call(self, node):
        """Maneja llamadas a funciones."""
        function_name = node.func.id
        
        # DETECCIÓN DE PRINT: Si es print, emitimos una instrucción especial
        if function_name == 'print':
            if node.args:
                arg = self.visit(node.args[0]) # Solo manejamos 1 argumento por simplicidad
                self.emit("PRINT", arg)
            return # Print no retorna valor usable en este contexto simplificado

        # Lógica normal para otras funciones (factorial, etc.)
        # 1. Evaluar argumentos
        args = [self.visit(arg) for arg in node.args]
        for arg in reversed(args):
            self.emit("PUSH_ARG", arg)
            
        # 2. Llamar a la función
        temp = self.new_temp()
        self.emit("CALL", function_name, len(args), temp)
        return temp

def generate_intermediate_code(ast_tree):
    """Función principal para generar el IR."""
    generator = IntermediateCodeGenerator()
    return generator.visit(ast_tree)