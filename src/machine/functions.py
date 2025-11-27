# src/machine/functions.py
from .base_generator import X86_64BaseGenerator

class FunctionGenerator(X86_64BaseGenerator):
    def handle_func_start(self, arg1):
        self.asm_code.append(f"\n{arg1}:")
        self.emit_asm("push rbp")
        self.emit_asm("mov rbp, rsp")
        self.emit_asm("sub rsp, 8", "Espacio para guardar RDI (n) localmente")
        self.emit_asm("mov qword [rbp-8], rdi", "Guardar 'n' localmente")

    def handle_return(self, arg1):
        reg_val = self.new_reg()
        self.load_val(arg1, reg_val)
        self.emit_asm(f"mov rax, {reg_val}", "Valor de retorno en RAX")
        self.free_reg(reg_val)
        self.emit_asm("jmp EPILOGUE", "Saltar al epílogo")

    def handle_push_arg(self, arg1):
        reg_arg = self.new_reg()
        self.load_val(arg1, reg_arg)
        self.emit_asm(f"mov rdi, {reg_arg}", "Mover argumento a RDI")
        self.free_reg(reg_arg)
        
    def handle_call(self, arg1):
        self.emit_asm(f"call {arg1}")