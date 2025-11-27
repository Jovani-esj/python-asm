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
        line = f"    {instruction:<30}; {comment}" if comment else f"    {instruction}"
        self.current_code_block.append(line)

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
        exclude_names = set()
        
        # First pass: Identify labels and function names to exclude
        for instruction in intermediate_code:
            parts = instruction.split('\t')
            op = parts[0]
            arg1 = parts[1] if len(parts) > 1 else ''
            
            if op == 'FUNC_START' or op == 'LABEL':
                if arg1:
                    exclude_names.add(arg1)
        
        # Second pass: Collect variables, excluding known labels/functions
        for instruction in intermediate_code:
            parts = instruction.split('\t')
            op = parts[0]
            args = parts[1:]
            
            # Collect temporaries and variables
            for arg in args:
                if not arg: continue
                if arg.startswith('t') and arg[1:].isdigit():
                    self.temporaries_to_declare.add(arg)
                elif arg.isidentifier() and not arg in ['print', 'factorial'] and arg not in exclude_names: 
                    self.variables.add(arg)
                elif arg.startswith('"') or arg.startswith("'"):
                    self.get_string_label(arg)

    def generate_print_int(self):
        """Genera la subrutina print_int."""
        # Helper functions are always added to functions_code (or global asm_code before split)
        # We will append them to a helper list or just print them first.
        # Let's use a temporary list for helpers.
        helpers = []
        
        helpers.append("\nprint_int:")
        helpers.append("    mov rcx, buffer_end")
        helpers.append("    mov rbx, 10")
        helpers.append("    mov byte [rcx], 10            ; Newline")
        helpers.append("    dec rcx")
        helpers.append("    mov rax, rdi                  ; Value to print")
        
        helpers.append(".next_digit:")
        helpers.append("    xor rdx, rdx")
        helpers.append("    div rbx")
        helpers.append("    add dl, '0'")
        helpers.append("    mov [rcx], dl")
        helpers.append("    dec rcx")
        helpers.append("    test rax, rax")
        helpers.append("    jnz .next_digit")
        
        helpers.append("    inc rcx")
        helpers.append("    mov rsi, rcx")
        helpers.append("    mov rdx, buffer_end + 1")
        helpers.append("    sub rdx, rcx")
        helpers.append("    mov rax, 1                    ; sys_write")
        helpers.append("    mov rdi, 1                    ; stdout")
        helpers.append("    syscall")
        helpers.append("    ret")
        
        self.functions_code.extend(helpers)
        
        # Add buffer to BSS
        self.bss_section.append("buffer: resb 21")
        self.bss_section.append("buffer_end equ buffer + 20")

    def generate_print_string(self):
        """Genera la subrutina print_string."""
        helpers = []
        helpers.append("\nprint_string:")
        # Calculate length
        helpers.append("    push rsi")
        helpers.append("    xor rdx, rdx")
        helpers.append(".strlen:")
        helpers.append("    cmp byte [rsi + rdx], 0")
        helpers.append("    je .done_len")
        helpers.append("    inc rdx")
        helpers.append("    jmp .strlen")
        helpers.append(".done_len:")
        helpers.append("    pop rsi")
        
        helpers.append("    mov rax, 1                    ; sys_write")
        helpers.append("    mov rdi, 1                    ; stdout")
        helpers.append("    syscall")
        
        # Print newline
        helpers.append("    push 10")
        helpers.append("    mov rsi, rsp")
        helpers.append("    mov rdx, 1")
        helpers.append("    mov rax, 1")
        helpers.append("    mov rdi, 1")
        helpers.append("    syscall")
        helpers.append("    add rsp, 8")
        
        helpers.append("    ret")
        self.functions_code.extend(helpers)

    def generate_x86_code(self, intermediate_code):
        """Método base que debe ser implementado o usado por las subclases."""
        self.data_section = []
        self.bss_section = []
        self.functions_code = []
        self.main_code = []
        self.current_code_block = self.main_code # Default to main
        
        self.collect_info(intermediate_code)
        
        # --- Cabecera y Sección .data ---
        self.data_section.append("section .data")
        # Variables globales y temporales
        for var in sorted(list(self.variables | self.temporaries_to_declare)):
            self.add_data(f"{var}: dq 0")
            
        # --- Sección .bss ---
        self.bss_section.append("section .bss")

        # --- Sección .text ---
        # Helper functions
        self.generate_print_int()
        self.generate_print_string()
        
        # --- Generación del Código (Iteración sobre TAC) ---
        for instruction in intermediate_code:
            self.process_instruction(instruction)

        # Construct final assembly
        final_asm = []
        final_asm.extend(self.data_section)
        final_asm.append("")
        final_asm.extend(self.bss_section)
        final_asm.append("")
        final_asm.append("section .text")
        final_asm.append("global _start")
        final_asm.extend(self.functions_code)
        
        final_asm.append("\n_start:")
        final_asm.append("    and rsp, -16                  ; Align stack to 16 bytes")
        final_asm.extend(self.main_code)
        
        # Exit syscall
        final_asm.append("\n    ; Exit")
        final_asm.append("    mov rax, 60")
        final_asm.append("    xor rdi, rdi")
        final_asm.append("    syscall")

        return "\n".join(final_asm)

    def process_instruction(self, instruction):
        """Procesa una única instrucción TAC. Puede ser sobreescrito."""
        parts = instruction.split('\t')
        op = parts[0]
        arg1, arg2, result = parts[1:4] if len(parts) > 1 else ('', '', '')

        self.emit_asm(f"; {instruction.strip()}")

        if op == 'FUNC_START':
            self.current_code_block = self.functions_code
            self.current_code_block.append(f"\n{arg1}:")
            self.emit_asm("push rbp")
            self.emit_asm("mov rbp, rsp")
            self.local_vars = {} # Reset locals for new function
            self.current_local_offset = 8 # Start at rbp-8
            self.param_index = 0 # Track which parameter we are processing

        elif op == 'PARAM':
            # Map param index to register
            registers = ['rdi', 'rsi', 'rdx', 'rcx', 'r8', 'r9']
            if self.param_index < len(registers):
                reg = registers[self.param_index]
                self.emit_asm("sub rsp, 8", "Espacio para parametro")
                offset = f"rbp-{self.current_local_offset}"
                self.emit_asm(f"mov qword [{offset}], {reg}", f"Guardar param {arg1} desde {reg}")
                self.local_vars[arg1] = offset
                
                # Heuristic: Mark 'nombre' or 'estudiante' as STRING
                if arg1 in ['nombre', 'estudiante', 'mensaje'] or arg1.startswith('str_'):
                    self.var_types[arg1] = 'STRING'
                    
                self.current_local_offset += 8
                self.param_index += 1
            else:
                # Fallback for > 6 args (stack) - Not implemented for simplicity
                pass

        elif op == 'FUNC_END':
            self.current_code_block = self.main_code
            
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
            self.current_code_block.append(f"\n{arg1}:")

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
            self.emit_asm(f"push {reg_arg}", "Empujar argumento a pila")
            self.free_reg(reg_arg)
            
        elif op == 'CALL':
            # arg1 = function name
            # arg2 = num args
            # result = return var
            num_args = int(arg2) if arg2.isdigit() else 0
            
            # Pop args from stack into registers
            registers = ['rdi', 'rsi', 'rdx', 'rcx', 'r8', 'r9']
            
            # Pop in FORWARD order (rdi, rsi, rdx...) because Stack Top is LAST pushed arg (Arg 1).
            # Stack: [Arg N, ..., Arg 2, Arg 1] (Top)
            # We want Arg 1 in RDI. So pop RDI first.
            
            for i in range(min(num_args, 6)):
                reg = registers[i]
                self.emit_asm(f"pop {reg}", f"Recuperar arg {i+1} en {reg}")
            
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
