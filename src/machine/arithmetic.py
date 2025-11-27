# src/machine/arithmetic.py
from .base_generator import X86_64BaseGenerator

class ArithmeticGenerator(X86_64BaseGenerator):
    def handle_arithmetic(self, op, arg1, arg2, result):
        reg1 = self.new_reg()
        reg2 = self.new_reg()
        
        # Cargar operandos
        self._load_operand(arg1, reg1)
        self._load_operand(arg2, reg2)
        
        # Realizar operación
        if op == '+': 
            self.emit_asm(f"add {reg1}, {reg2}")
        elif op == '-': 
            self.emit_asm(f"sub {reg1}, {reg2}")
        elif op == '*': 
            self.emit_asm(f"mov rax, {reg1}")
            self.emit_asm(f"imul {reg2}")
            self.emit_asm(f"mov {reg1}, rax")
        elif op == '/': 
            self.emit_asm(f"mov rax, {reg1}")
            self.emit_asm(f"mov rdx, 0")
            self.emit_asm(f"idiv {reg2}")
            self.emit_asm(f"mov {reg1}, rax")
        
        self.store_val(reg1, result) 
        self.free_reg(reg2)
        self.free_reg(reg1)
    
    def _load_operand(self, operand, reg):
        if operand == 'n': 
            self.emit_asm(f"mov {reg}, qword [rbp-8]", "Cargar 'n'")
        elif operand == 't2': 
            self.emit_asm(f"mov {reg}, rax", "Cargar resultado de CALL")
        else: 
            self.load_val(operand, reg)