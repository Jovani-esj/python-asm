# src/intermediate/functions.py
import ast
from .base_generator import BaseGenerator

class FunctionGenerator(BaseGenerator):
    def visit_FunctionDef(self, node):
        self.emit("FUNC_START", node.name)
        for arg in node.args.args:
            self.emit("PARAM", arg.arg)
        for stmt in node.body:
            self.visit(stmt)
        self.emit("FUNC_END", node.name)

    def visit_Call(self, node):
        function_name = node.func.id
        
        if function_name == 'print':
            if node.args:
                arg = self.visit(node.args[0])
                self.emit("PRINT", arg)
            return

        args = [self.visit(arg) for arg in node.args]
        for arg in reversed(args):
            self.emit("PUSH_ARG", arg)
            
        temp = self.new_temp()
        self.emit("CALL", function_name, len(args), temp)
        return temp