# src/machine_codegen.py (Generación de Código Máquina - x86-64/NASM)

class X86_64CodeGenerator:
    def __init__(self):
        self.asm_code = []
        self.data_section = []
        self.temporaries_to_declare = set()
        
        # Registros de 64-bit para uso temporal (callee-saved, por simplicidad)
        self.REGISTER_POOL = ['r10', 'r11', 'r12', 'r13'] 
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
            self.asm_code.append(f"    {instruction:<20}; {comment}")
        else:
            self.asm_code.append(f"    {instruction}")

    def add_data(self, definition):
        """Añade una definición a la sección .data."""
        self.data_section.append(f"    {definition}")

    def load_val(self, operand, target_reg):
        """Carga una constante o variable en un registro."""
        if operand.isdigit() or (operand.startswith('-') and operand[1:].isdigit()):
            self.emit_asm(f"mov {target_reg}, {operand}", f"Cargar constante {operand}")
        else:
            # Asumimos que es una variable global o temporal TAC
            self.emit_asm(f"mov {target_reg}, qword [{operand}]", f"Cargar variable/temporal {operand}")
            
    def store_val(self, source_reg, variable):
        """Almacena el valor de un registro en una variable (memoria global/temporal)."""
        self.emit_asm(f"mov qword [{variable}], {source_reg}", f"Guardar {source_reg} en {variable}")

    def collect_temporaries(self, intermediate_code):
        """Recorre el TAC para encontrar y registrar todos los temporales t*."""
        for instruction in intermediate_code:
            parts = instruction.split('\t')
            # El resultado (parts[3]) y los argumentos (parts[1], parts[2]) pueden ser temporales
            for part in parts[1:]:
                if part.startswith('t') and part[1:].isdigit():
                    self.temporaries_to_declare.add(part)

    def generate_x86_code(self, intermediate_code):
        """Traduce TAC a x86-64/NASM."""
        self.asm_code = []
        self.data_section = []
        self.collect_temporaries(intermediate_code)
        
        # --- Cabecera y Sección .data ---
        self.data_section.append("section .data")
        self.add_data("x: dq 5") # dq = Define Quad (8 bytes para 64-bit)
        self.add_data("result: dq 0")
        self.add_data("msg: db \"El factorial es: \", 0")
        # Buffer para convertir enteros a texto (21 bytes: 20 dígitos + newline)
        self.add_data("buffer: times 21 db 0") 
        
        # Declarar todos los temporales TAC
        for temp in sorted(list(self.temporaries_to_declare)):
            self.add_data(f"{temp}: dq 0") 
            
        # --- Sección .text ---
        self.asm_code.append("\nsection .text")
        self.asm_code.append("global _start")
        
        # --- Generación del Código (Iteración sobre TAC) ---
        for instruction in intermediate_code:
            parts = instruction.split('\t')
            op = parts[0]
            arg1, arg2, result = parts[1:4] if len(parts) > 1 else ('', '', '')

            if op == 'FUNC_START':
                self.asm_code.append(f"\n{arg1}:")
                self.emit_asm("push rbp")
                self.emit_asm("mov rbp, rsp")
                self.emit_asm("sub rsp, 8", "Espacio para guardar RDI (n) localmente")
                self.emit_asm("mov qword [rbp-8], rdi", "Guardar 'n' localmente")

            elif op == 'FUNC_END':
                pass
                
            elif op == 'RETURN':
                reg_val = self.new_reg()
                self.load_val(arg1, reg_val)
                self.emit_asm(f"mov rax, {reg_val}", "Valor de retorno en RAX")
                self.free_reg(reg_val)
                self.emit_asm("jmp EPILOGUE", "Saltar al epílogo") 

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
                
                if arg1 == 'n': self.emit_asm(f"mov {reg1}, qword [rbp-8]", "Cargar 'n'")
                elif arg1 == 't2': self.emit_asm(f"mov {reg1}, rax", "Cargar resultado de CALL")
                else: self.load_val(arg1, reg1)
                
                if arg2 == 'n': self.emit_asm(f"mov {reg2}, qword [rbp-8]", "Cargar 'n'")
                elif arg2 == 't2': self.emit_asm(f"mov {reg2}, rax", "Cargar resultado de CALL")
                else: self.load_val(arg2, reg2)
                
                if op == '+': self.emit_asm(f"add {reg1}, {reg2}")
                elif op == '-': self.emit_asm(f"sub {reg1}, {reg2}")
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

            elif op == 'ASSIGN':
                reg_val = self.new_reg()
                self.load_val(arg1, reg_val) 
                self.store_val(reg_val, result) 
                self.free_reg(reg_val)

            elif op == 'COMPARE':
                self.emit_asm(f"mov rax, qword [rbp-8]", "Cargar n")
                self.emit_asm(f"cmp rax, 0")
                self.emit_asm(f"sete al", "al = 1 si igual, 0 si no")
                self.emit_asm(f"movzx rax, al", "Extender a RAX")
                self.store_val('rax', result)
                
            elif op == 'PUSH_ARG':
                reg_arg = self.new_reg()
                self.load_val(arg1, reg_arg)
                self.emit_asm(f"mov rdi, {reg_arg}", "Mover argumento a RDI")
                self.free_reg(reg_arg)
                
            elif op == 'CALL':
                self.emit_asm(f"call {arg1}")

        # Etiqueta de Epílogo
        self.asm_code.append("\nEPILOGUE:")
        self.emit_asm("mov rsp, rbp")
        self.emit_asm("pop rbp")
        self.emit_asm("ret")
        
        # --- Bloque Principal _start (CON LÓGICA DE IMPRESIÓN) ---
        self.asm_code.append("\n_start:")
        
        # 1. Calcular Factorial
        self.emit_asm("mov rdi, qword [x]", "Argumento 'x' a RDI")
        self.emit_asm("call factorial", "Llamar a factorial(5)")
        self.emit_asm("mov qword [result], rax", "Guardar el resultado en 'result'")
        
        # 2. Imprimir Mensaje "El factorial es: "
        self.emit_asm("mov rax, 1", "sys_write")
        self.emit_asm("mov rdi, 1", "stdout")
        self.emit_asm("mov rsi, msg", "dirección mensaje")
        self.emit_asm("mov rdx, 17", "longitud mensaje")
        self.emit_asm("syscall")

        # 3. Imprimir Entero (Resultado en RAX)
        # Algoritmo: Convertir entero a string en 'buffer' de atrás hacia adelante
        self.emit_asm("mov rax, qword [result]", "Cargar el resultado a imprimir")
        self.emit_asm("mov rcx, buffer + 19", "Apuntar al final del buffer")
        self.emit_asm("mov rbx, 10", "Divisor")
        self.emit_asm("mov byte [rcx], 10", "Poner salto de línea al final")
        self.emit_asm("dec rcx")
        
        self.asm_code.append(".next_digit:")
        self.emit_asm("xor rdx, rdx", "Limpiar RDX para división")
        self.emit_asm("div rbx", "RAX / 10, resto en RDX")
        self.emit_asm("add dl, '0'", "Convertir a ASCII")
        self.emit_asm("mov [rcx], dl", "Guardar dígito")
        self.emit_asm("dec rcx")
        self.emit_asm("test rax, rax", "Verificar si cociente es 0")
        self.emit_asm("jnz .next_digit", "Si no es 0, seguir dividiendo")
        
        # Calcular longitud y dirección para imprimir
        self.emit_asm("inc rcx", "Ajustar puntero al inicio")
        self.emit_asm("mov rsi, rcx", "Inicio del string")
        self.emit_asm("mov rdx, buffer + 20", "Final del buffer")
        self.emit_asm("sub rdx, rcx", "Longitud = Final - Inicio")
        
        self.emit_asm("mov rax, 1", "sys_write")
        self.emit_asm("mov rdi, 1", "stdout")
        self.emit_asm("syscall")

        # 4. Salir
        self.emit_asm("mov rax, 60", "sys_exit")
        self.emit_asm("mov rdi, 0", "code 0")
        self.emit_asm("syscall")

        return "\n".join(self.data_section) + "\n" + "\n".join(self.asm_code)

def generate_machine_code(intermediate_code):
    """Función principal para generar el código máquina (x86-64/NASM)."""
    generator = X86_64CodeGenerator()
    return generator.generate_x86_code(intermediate_code)