from src.generators.base_generator import BaseCodeGenerator

class Problem1Generator(BaseCodeGenerator):
    """Generador de código específico para el Problema 1: Promedio."""
    
    def generate_x86_code(self, intermediate_code):
        # Override to add a specific header
        code = super().generate_x86_code(intermediate_code)
        return "; --- Generado por Problem1Generator (Optimizado) ---\n" + code

    def process_instruction(self, instruction):
        parts = instruction.split('\t')
        op = parts[0]
        arg1, arg2, result = parts[1:4] if len(parts) > 1 else ('', '', '')

        if op == 'ASSIGN':
            # Optimización: Asignación directa de constantes enteras a memoria
            # Evita usar un registro temporal si el valor es un número pequeño
            if arg1.isdigit() or (arg1.startswith('-') and arg1[1:].isdigit()):
                self.emit_asm(f"; {instruction.strip()} (Optimized)")
                if result in self.local_vars:
                    offset = self.local_vars[result]
                    self.emit_asm(f"mov qword [{offset}], {arg1}")
                else:
                    self.emit_asm(f"mov qword [{result}], {arg1}")
                
                self.var_types[result] = 'INT'
                return

        # Para otras instrucciones, usar la implementación base
        super().process_instruction(instruction)
