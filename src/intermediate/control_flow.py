# src/intermediate/control_flow.py
import ast
from .base_generator import BaseGenerator

class ControlFlowGenerator(BaseGenerator):
    def visit_If(self, node):
        end_label = self.new_label("IF_END")
        else_label = self.new_label("ELSE")
        
        test_result = self.visit(node.test)
        
        self.emit("JUMP_IF_FALSE", test_result, else_label)
        
        for stmt in node.body:
            self.visit(stmt)
        self.emit("JUMP", end_label)
        
        self.emit("LABEL", else_label)
        for stmt in node.orelse:
            self.visit(stmt)
            
        self.emit("LABEL", end_label)
        
    def visit_Compare(self, node):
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
        value_result = self.visit(node.value)
        self.emit("RETURN", value_result)