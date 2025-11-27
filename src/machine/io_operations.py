# src/machine/io_operations.py
from .base_generator import X86_64BaseGenerator

class IOGenerator(X86_64BaseGenerator):
    def generate_io_section(self):
        """Genera sección de datos para I/O según el problema"""
        if self.current_problem == "factorial":
            self._generate_factorial_io()
        elif self.current_problem == "student":
            self._generate_student_io()
        elif self.current_problem == "inventory":
            self._generate_inventory_io()
        elif self.current_problem == "strings":
            self._generate_strings_io()
        else:
            self._generate_generic_io()
    
    def _generate_factorial_io(self):
        self.add_data("x: dq 5")
        self.add_data("result: dq 0")
        self.add_data("msg: db \"El factorial es: \", 0")
        self.add_data("buffer: times 21 db 0")
    
    def _generate_student_io(self):
        self.add_data("student_name: db \"Juan Perez\", 0")
        self.add_data("student_grade: dq 85")
        self.add_data("msg_grade: db \"Calificacion: \", 0")
        self.add_data("buffer: times 21 db 0")
    
    def _generate_inventory_io(self):
        self.add_data("product_count: dq 10")
        self.add_data("product_price: dq 25")
        self.add_data("total: dq 0")
        self.add_data("msg_total: db \"Total: $\", 0")
        self.add_data("buffer: times 21 db 0")
    
    def _generate_strings_io(self):
        self.add_data("string1: db \"Hola \", 0")
        self.add_data("string2: db \"Mundo\", 0")
        self.add_data("result_str: times 20 db 0")
        self.add_data("msg_result: db \"Concatenado: \", 0")
    
    def _generate_generic_io(self):
        self.add_data("x: dq 5")
        self.add_data("result: dq 0")
        self.add_data("buffer: times 21 db 0")