# src/machine/control_flow.py
from .base_generator import X86_64BaseGenerator

class ControlFlowGenerator(X86_64BaseGenerator):
    def handle_jump_if_false(self, arg1, arg2):
        reg_cond = self.new_reg()
        self.load_val(arg1, reg_cond)
        self.emit_asm(f"cmp {reg_cond}, 0")
        self.emit_asm(f"je {arg2}", f"Saltar a {arg2} si condición falsa")
        self.free_reg(reg_cond)

    def handle_label(self, arg1):
        self.asm_code.append(f"\n{arg1}:")

    def handle_jump(self, arg1):
        self.emit_asm(f"jmp {arg1}")

    def handle_compare(self, result):
        self.emit_asm(f"mov rax, qword [rbp-8]", "Cargar n")
        self.emit_asm(f"cmp rax, 0")
        self.emit_asm(f"sete al", "al = 1 si igual, 0 si no")
        self.emit_asm(f"movzx rax, al", "Extender a RAX")
        self.store_val('rax', result)