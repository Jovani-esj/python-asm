# src/intermediate/expressions.py
import ast
from .base_generator import BaseGenerator

class ExpressionGenerator(BaseGenerator):
    def visit_Assign(self, node):
        target = node.targets[0].id
        value_result = self.visit(node.value)
        self.emit("ASSIGN", value_result, None, target)
        
    def visit_BinOp(self, node):
        left_result = self.visit(node.left)
        right_result = self.visit(node.right)
        op_symbol = {
            ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.Div: '/'
        }.get(type(node.op))
        
        temp = self.new_temp()
        self.emit(op_symbol, left_result, right_result, temp)
        return temp

    def visit_Constant(self, node):
        return str(node.value)

    def visit_Name(self, node):
        return node.id