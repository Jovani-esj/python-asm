from src.generators.base_generator import BaseCodeGenerator

class Problem3Generator(BaseCodeGenerator):
    """Generador de código específico para el Problema 3: Cadenas."""
    
    def __init__(self):
        super().__init__()
        self.in_custom_function = False

    def generate_x86_code(self, intermediate_code):
        # Add custom BSS for result buffer
        code = super().generate_x86_code(intermediate_code)
        # We need to inject the buffer definition if not present, but BaseCodeGenerator adds it.
        # However, we might need a separate buffer for the inverted string if we want to be safe,
        # or reuse the print buffer if it's large enough.
        # Let's add a specific buffer for inversion results to be safe.
        self.bss_section.append("invert_buffer: resb 256")
        return "\n".join(self.data_section) + "\n\n" + "\n".join(self.bss_section) + "\n" + "\n".join(self.asm_code) + "\n" + "\n".join(self.functions_code) + "\n" + "\n".join(self.main_code) + "\n" + self.generate_exit()

    def generate_exit(self):
        return """
_exit_program:
    mov rax, 60
    xor rdi, rdi
    syscall
"""

    # Override generate_x86_code to handle the structure correctly? 
    # Actually BaseCodeGenerator.generate_x86_code constructs the string. 
    # I should modify BaseCodeGenerator to be more flexible or just patch the output string?
    # The BaseCodeGenerator returns the full string. 
    # So my override above is slightly wrong because super().generate_x86_code() returns a string, not modifies state that I can append to.
    # I should override `process_instruction` and inject the code there.
    
    def process_instruction(self, instruction):
        parts = instruction.split('\t')
        op = parts[0]
        arg1 = parts[1] if len(parts) > 1 else ''

        if op == 'FUNC_START' and arg1 == 'invertir_cadena':
            self.in_custom_function = True
            self.current_code_block = self.functions_code
            self.current_code_block.append(f"\n{arg1}:")
            self.emit_asm("push rbp")
            self.emit_asm("mov rbp, rsp")
            
            # Custom implementation of string reversal
            # Param 1 (string pointer) is in RDI (after our fix in BaseCodeGenerator)
            # But wait, BaseCodeGenerator's CALL pops into RDI.
            # So here we expect RDI to have the string address.
            
            # However, the standard prologue in BaseCodeGenerator moves RDI to stack.
            # Since we are skipping BaseCodeGenerator's FUNC_START logic for this function,
            # we must handle parameters ourselves if we want to use stack, or just use RDI directly.
            
            # Let's use RDI directly.
            # Algorithm:
            # 1. Find length of string in RDI.
            # 2. Copy to 'invert_buffer' in reverse.
            # 3. Return 'invert_buffer' address in RAX.
            
            self.emit_asm("; Custom String Inversion Implementation")
            self.emit_asm("mov rsi, rdi", "Source string")
            self.emit_asm("mov rdi, invert_buffer", "Destination buffer")
            
            # Find length
            self.emit_asm("push rsi")
            self.emit_asm("xor rcx, rcx", "Length counter")
            self.current_code_block.append(".find_len:")
            self.emit_asm("cmp byte [rsi + rcx], 0")
            self.emit_asm("je .len_found")
            self.emit_asm("inc rcx")
            self.emit_asm("jmp .find_len")
            self.current_code_block.append(".len_found:")
            self.emit_asm("pop rsi")
            
            # Copy reversed
            # RSI = Source start
            # RDI = Dest start
            # RCX = Length
            
            self.emit_asm("test rcx, rcx")
            self.emit_asm("jz .done_reverse", "Empty string")
            
            self.emit_asm("add rsi, rcx")
            self.emit_asm("dec rsi", "Point to last char")
            
            self.current_code_block.append(".copy_loop:")
            self.emit_asm("mov al, [rsi]")
            self.emit_asm("mov [rdi], al")
            self.emit_asm("dec rsi")
            self.emit_asm("inc rdi")
            self.emit_asm("dec rcx")
            self.emit_asm("jnz .copy_loop")
            
            self.current_code_block.append(".done_reverse:")
            self.emit_asm("mov byte [rdi], 0", "Null terminator")
            
            self.emit_asm("mov rax, invert_buffer", "Return result pointer")
            self.emit_asm("mov rsp, rbp")
            self.emit_asm("pop rbp")
            self.emit_asm("ret")
            return # Skip default processing

        if op == 'CALL' and arg1 == 'invertir_cadena':
            super().process_instruction(instruction)
            # Force result type to STRING so subsequent ASSIGN and PRINT treat it correctly
            parts = instruction.split('\t')
            result = parts[3] if len(parts) > 3 else ''
            if result:
                self.var_types[result] = 'STRING'
            return

        if op == 'FUNC_END' and self.in_custom_function:
            self.in_custom_function = False
            self.current_code_block = self.main_code # Switch back to main
            return

        if self.in_custom_function:
            return # Ignore generated TAC inside this function

        # Default processing for everything else
        super().process_instruction(instruction)

    def generate_x86_code(self, intermediate_code):
        # We need to ensure 'invert_buffer' is in BSS.
        # BaseCodeGenerator clears sections in generate_x86_code.
        # So we should override it, call super, and then inject BSS?
        # No, super().generate_x86_code() returns the string.
        # We can just append the BSS definition to the string? 
        # Or better: BaseCodeGenerator.generate_x86_code calls collect_info then process_instruction.
        # We can override collect_info to add the BSS?
        # Or just add it in __init__? No, data structures are reset.
        
        # Let's override generate_x86_code, call super, and replace "section .bss" with "section .bss\ninvert_buffer: resb 256".
        
        asm = super().generate_x86_code(intermediate_code)
        return asm.replace("section .bss", "section .bss\n    invert_buffer: resb 256")

