# src/generators/base_generator.py

class BaseCodeGenerator:
    def __init__(self):
        self.asm_code = []
        self.data_section = []
        self.bss_section = []
        self.temporaries_to_declare = set()
        self.strings_to_declare = {} # Map string content -> label
        self.string_counter = 0
        self.variables = set()
        self.var_types = {} # Map variable/temp -> 'INT' or 'STRING'
        self.local_vars = {} # Map local var name -> stack offset (e.g., 'rbp-8')
        self.param_offset = 8
        
        # Registros de 64-bit para uso temporal
        self.REGISTER_POOL = ['r10', 'r11', 'r12', 'r13', 'r14', 'r15'] 
        self.temp_reg_pool = list(self.REGISTER_POOL)
        self.temp_reg_in_use = set()

    def new_reg(self):
        """Asigna un registro temporal disponible."""
        if self.temp_reg_pool:
            reg = self.temp_reg_pool.pop(0)
            self.temp_reg_in_use.add(reg)
            return reg
        raise Exception("ERROR: No hay registros temporales disponibles (necesita Spilling).")

    def free_reg(self, reg):
        """Libera un registro temporal."""
        if reg in self.temp_reg_in_use:
            self.temp_reg_in_use.remove(reg)
            self.temp_reg_pool.append(reg)

    def emit_asm(self, instruction, comment=""):
        """Añade una línea de código Ensamblador x86-64."""
        if comment:
            self.asm_code.append(f"    {instruction:<30}; {comment}")
        else:
            self.asm_code.append(f"    {instruction}")

    def add_data(self, definition):
        """Añade una definición a la sección .data."""
        self.data_section.append(f"    {definition}")

    def get_string_label(self, text):
        """Obtiene o crea una etiqueta para una constante de cadena."""
        # Remove quotes
        content = text.strip('"\'')
        if content in self.strings_to_declare:
            return self.strings_to_declare[content]
        
        label = f"str_{self.string_counter}"
        self.string_counter += 1
        self.strings_to_declare[content] = label
        # Escape quotes for NASM
        nasm_content = content.replace("'", "', 39, '")
        self.add_data(f'{label}: db "{nasm_content}", 0')
        return label

    def load_val(self, operand, target_reg):
        """Carga una constante o variable en un registro."""
        if operand.isdigit() or (operand.startswith('-') and operand[1:].isdigit()):
            self.emit_asm(f"mov {target_reg}, {operand}", f"Cargar constante {operand}")
        elif operand.startswith('"') or operand.startswith("'"):
            label = self.get_string_label(operand)
            self.emit_asm(f"mov {target_reg}, {label}", f"Cargar dirección string '{operand}'")
        elif operand in self.local_vars:
            offset = self.local_vars[operand]
            self.emit_asm(f"mov {target_reg}, qword [{offset}]", f"Cargar local {operand}")
        else:
            # Asumimos que es una variable global o temporal TAC
            self.emit_asm(f"mov {target_reg}, qword [{operand}]", f"Cargar variable/temporal {operand}")
            
    def store_val(self, source_reg, variable):
        """Almacena el valor de un registro en una variable (memoria global/temporal)."""
        if variable in self.local_vars:
            offset = self.local_vars[variable]
            self.emit_asm(f"mov qword [{offset}], {source_reg}", f"Guardar {source_reg} en local {variable}")
        else:
            self.emit_asm(f"mov qword [{variable}], {source_reg}", f"Guardar {source_reg} en {variable}")

    def collect_info(self, intermediate_code):
        """Recorre el TAC para encontrar variables, temporales y strings."""
        for instruction in intermediate_code:
            parts = instruction.split('\t')
            op = parts[0]
            args = parts[1:]
            
            # Collect temporaries and variables
            for arg in args:
                if not arg: continue
                if arg.startswith('t') and arg[1:].isdigit():
                    self.temporaries_to_declare.add(arg)
                elif arg.isidentifier() and not arg in ['print', 'factorial']: # Simple check
                    self.variables.add(arg)
                elif arg.startswith('"') or arg.startswith("'"):
                    self.get_string_label(arg)

    def generate_print_int(self):
        """Genera la subrutina print_int."""
        self.asm_code.append("\nprint_int:")
        self.emit_asm("mov rcx, buffer_end")
        self.emit_asm("mov rbx, 10")
        self.emit_asm("mov byte [rcx], 10", "Newline")
        self.emit_asm("dec rcx")
        self.emit_asm("mov rax, rdi", "Value to print")
        
        self.asm_code.append(".next_digit:")
        self.emit_asm("xor rdx, rdx")
        self.emit_asm("div rbx")
        self.emit_asm("add dl, '0'")
        self.emit_asm("mov [rcx], dl")
        self.emit_asm("dec rcx")
        self.emit_asm("test rax, rax")
        self.emit_asm("jnz .next_digit")
        
        self.emit_asm("inc rcx")
        self.emit_asm("mov rsi, rcx")
        self.emit_asm("mov rdx, buffer_end + 1")
        self.emit_asm("sub rdx, rcx")
        self.emit_asm("mov rax, 1", "sys_write")
        self.emit_asm("mov rdi, 1", "stdout")
        self.emit_asm("syscall")
        self.emit_asm("ret")
        
        # Add buffer to data
        self.add_data("buffer: times 21 db 0")
        self.add_data("buffer_end equ buffer + 20")

    def generate_print_string(self):
        """Genera la subrutina print_string."""
        self.asm_code.append("\nprint_string:")
        # Calculate length
        self.emit_asm("push rsi")
        self.emit_asm("xor rdx, rdx")
        self.asm_code.append(".strlen:")
        self.emit_asm("cmp byte [rsi + rdx], 0")
        self.emit_asm("je .done_len")
        self.emit_asm("inc rdx")
        self.emit_asm("jmp .strlen")
        self.asm_code.append(".done_len:")
        self.emit_asm("pop rsi")
        
        self.emit_asm("mov rax, 1", "sys_write")
        self.emit_asm("mov rdi, 1", "stdout")
        self.emit_asm("syscall")
        
        # Print newline
        self.emit_asm("push 10")
        self.emit_asm("mov rsi, rsp")
        self.emit_asm("mov rdx, 1")
        self.emit_asm("mov rax, 1")
        self.emit_asm("mov rdi, 1")
        self.emit_asm("syscall")
        self.emit_asm("add rsp, 8")
        
        self.emit_asm("ret")

    def generate_x86_code(self, intermediate_code):
        """Método base que debe ser implementado o usado por las subclases."""
        # Implementación por defecto (la misma que antes)
        self.asm_code = []
        self.data_section = []
        self.collect_info(intermediate_code)
        
        # --- Cabecera y Sección .data ---
        self.data_section.append("section .data")
        # Variables globales y temporales
        for var in sorted(list(self.variables | self.temporaries_to_declare)):
            self.add_data(f"{var}: dq 0")
            
        # --- Sección .text ---
        self.asm_code.append("\nsection .text")
        self.asm_code.append("global _start")
        
        # Helper functions
        self.generate_print_int()
        self.generate_print_string()
        
        self.asm_code.append("\n_start:")
        
        # --- Generación del Código (Iteración sobre TAC) ---
        for instruction in intermediate_code:
            self.process_instruction(instruction)

        # Exit syscall
        self.asm_code.append("\n    ; Exit")
        self.emit_asm("mov rax, 60")
        self.emit_asm("xor rdi, rdi")
        self.emit_asm("syscall")

        return "\n".join(self.data_section) + "\n" + "\n".join(self.asm_code)

    def process_instruction(self, instruction):
        """Procesa una única instrucción TAC. Puede ser sobreescrito."""
        parts = instruction.split('\t')
        op = parts[0]
        arg1, arg2, result = parts[1:4] if len(parts) > 1 else ('', '', '')

        self.emit_asm(f"; {instruction.strip()}")

        if op == 'FUNC_START':
            self.asm_code.append(f"\n{arg1}:")
            self.emit_asm("push rbp")
            self.emit_asm("mov rbp, rsp")
            self.local_vars = {} # Reset locals for new function
            self.param_offset = 8

        elif op == 'PARAM':
            self.emit_asm("sub rsp, 8", "Espacio para parametro")
            self.emit_asm(f"mov qword [rbp-8], rdi", f"Guardar param {arg1}")
            self.local_vars[arg1] = "rbp-8"

        elif op == 'FUNC_END':
            pass 
            
        elif op == 'RETURN':
            reg_val = self.new_reg()
            self.load_val(arg1, reg_val)
            self.emit_asm(f"mov rax, {reg_val}", "Valor de retorno en RAX")
            self.free_reg(reg_val)
            self.emit_asm("mov rsp, rbp")
            self.emit_asm("pop rbp")
            self.emit_asm("ret")

        elif op == 'JUMP_IF_FALSE':
            reg_cond = self.new_reg()
            self.load_val(arg1, reg_cond)
            self.emit_asm(f"cmp {reg_cond}, 0")
            self.emit_asm(f"je {arg2}", f"Saltar a {arg2} si condición falsa")
            self.free_reg(reg_cond)

        elif op == 'LABEL':
            self.asm_code.append(f"\n{arg1}:")

        elif op == 'JUMP':
            self.emit_asm(f"jmp {arg1}")
        
        elif op in ('+', '-', '*', '/'):
            reg1 = self.new_reg()
            reg2 = self.new_reg()
            
            self.load_val(arg1, reg1)
            self.load_val(arg2, reg2)
            
            if op == '+': self.emit_asm(f"add {reg1}, {reg2}")
            elif op == '-': self.emit_asm(f"sub {reg1}, {reg2}")
            elif op == '*': 
                self.emit_asm(f"mov rax, {reg1}")
                self.emit_asm(f"imul {reg2}")
                self.emit_asm(f"mov {reg1}, rax")
            elif op == '/': 
                self.emit_asm(f"mov rax, {reg1}")
                self.emit_asm(f"xor rdx, rdx") 
                self.emit_asm(f"cqo") 
                self.emit_asm(f"idiv {reg2}")
                self.emit_asm(f"mov {reg1}, rax")
            
            self.store_val(reg1, result) 
            self.var_types[result] = 'INT'
            self.free_reg(reg2)
            self.free_reg(reg1)

        elif op == 'ASSIGN':
            reg_val = self.new_reg()
            self.load_val(arg1, reg_val) 
            self.store_val(reg_val, result)
            
            if arg1.startswith('"') or arg1.startswith("'"):
                self.var_types[result] = 'STRING'
            elif arg1 in self.var_types:
                self.var_types[result] = self.var_types[arg1]
            else:
                self.var_types[result] = 'INT' 
                
            self.free_reg(reg_val)

        elif op == 'COMPARE':
            reg1 = self.new_reg()
            reg2 = self.new_reg()
            self.load_val(arg1, reg1)
            self.load_val(arg2, reg2)
            self.emit_asm(f"cmp {reg1}, {reg2}")
            self.free_reg(reg1)
            self.free_reg(reg2)

        elif op == 'OP_CODE':
            reg_res = self.new_reg()
            if arg1 == '==': self.emit_asm("sete al")
            elif arg1 == '!=': self.emit_asm("setne al")
            elif arg1 == '<': self.emit_asm("setl al")
            elif arg1 == '>': self.emit_asm("setg al")
            elif arg1 == '<=': self.emit_asm("setle al")
            elif arg1 == '>=': self.emit_asm("setge al")
            
            self.emit_asm("movzx rax, al")
            self.emit_asm(f"mov {reg_res}, rax")
            self.store_val(reg_res, result)
            self.free_reg(reg_res)

        elif op == 'PUSH_ARG':
            reg_arg = self.new_reg()
            self.load_val(arg1, reg_arg)
            self.emit_asm(f"mov rdi, {reg_arg}", "Mover argumento a RDI")
            self.free_reg(reg_arg)
            
        elif op == 'CALL':
            self.emit_asm(f"call {arg1}")
            self.emit_asm(f"mov qword [{result}], rax", "Guardar resultado")
            self.var_types[result] = 'INT' 

        elif op == 'PRINT':
            is_string = False
            if arg1.startswith('"') or arg1.startswith("'"):
                is_string = True
            elif self.var_types.get(arg1) == 'STRING':
                is_string = True
            
            reg_arg = self.new_reg()
            self.load_val(arg1, reg_arg)
            
            if is_string:
                self.emit_asm(f"mov rsi, {reg_arg}", "Arg string")
                self.emit_asm("call print_string")
            else:
                self.emit_asm(f"mov rdi, {reg_arg}", "Arg int")
                self.emit_asm("call print_int")
                
            self.free_reg(reg_arg)
