# src/machine/base_generator.py
class X86_64BaseGenerator:
    def __init__(self):
        self.asm_code = []
        self.data_section = []
        self.temporaries_to_declare = set()
        self.REGISTER_POOL = ['r10', 'r11', 'r12', 'r13'] 
        self.temp_reg_pool = list(self.REGISTER_POOL)
        self.temp_reg_in_use = set()
        self.current_problem = "generic"
    def new_reg(self):
        if self.temp_reg_pool:
            reg = self.temp_reg_pool.pop(0)
            self.temp_reg_in_use.add(reg)
            return reg
        raise Exception("ERROR: No hay registros temporales disponibles.")

    def free_reg(self, reg):
        if reg in self.temp_reg_in_use:
            self.temp_reg_in_use.remove(reg)
            self.temp_reg_pool.append(reg)

    def emit_asm(self, instruction, comment=""):
        if comment:
            self.asm_code.append(f"    {instruction:<20}; {comment}")
        else:
            self.asm_code.append(f"    {instruction}")

    def add_data(self, definition):
        self.data_section.append(f"    {definition}")

    def load_val(self, operand, target_reg):
        if operand.isdigit() or (operand.startswith('-') and operand[1:].isdigit()):
            self.emit_asm(f"mov {target_reg}, {operand}", f"Cargar constante {operand}")
        else:
            self.emit_asm(f"mov {target_reg}, qword [{operand}]", f"Cargar variable/temporal {operand}")
            
    def store_val(self, source_reg, variable):
        self.emit_asm(f"mov qword [{variable}], {source_reg}", f"Guardar {source_reg} en {variable}")

    def collect_temporaries(self, intermediate_code):
        for instruction in intermediate_code:
            parts = instruction.split('\t')
            for part in parts[1:]:
                if part.startswith('t') and part[1:].isdigit():
                    self.temporaries_to_declare.add(part)