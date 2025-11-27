# gui/translator_gui.py
import tkinter as tk
import os
from tkinter import ttk, scrolledtext
from src.main_translator import translate # Importamos nuestro controlador principal

class TranslatorGUI:
    def __init__(self, master):
        self.master = master
        master.title("PyCodeTranslate: Python a Código Máquina")
        master.geometry("1200x750")

        # Configuración de estilos
        style = ttk.Style()
        style.configure("TButton", font=("Arial", 10))
        style.configure("TLabel", font=("Arial", 10, "bold"))
        style.configure("Title.TLabel", font=("Arial", 14, "bold"))

        # --- 1. Marco Principal ---
        main_frame = ttk.Frame(master, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # Configurar las columnas para que se expandan
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(1, weight=1) # Fila de los editores de código

        # --- 2. Título ---
        ttk.Label(main_frame, text="Traductor Python a Ensamblador MIPS", style="Title.TLabel").grid(
            row=0, column=0, columnspan=3, pady=10)

        # --- 3. Sección de Entrada de Código Python ---
        self._create_input_section(main_frame, 0)

        # --- 4. Secciones de Salida (Código Intermedio y Código Máquina) ---
        self._create_output_section(main_frame, 1, "Código Intermedio (TAC)", "ir_output")
        self._create_output_section(main_frame, 2, "Código Máquina (Ensamblador MIPS)", "mips_output")

        # --- 5. Botón de Traducción ---
        ttk.Button(main_frame, text="Traducir Código", command=self.run_translation).grid(
            row=2, column=0, columnspan=3, pady=10)
        
        # --- 6. Área de Mensajes y Emulador ---
        self.status_label = ttk.Label(main_frame, text="Listo para traducir.", foreground="blue")
        self.status_label.grid(row=3, column=0, columnspan=3, pady=5)
        
        self._create_emulator_instructions(main_frame)

    def _create_input_section(self, parent, column):
        """Crea el widget de entrada para el código Python."""
        frame = ttk.Frame(parent)
        frame.grid(row=1, column=column, sticky="nsew", padx=5, pady=5)
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        ttk.Label(frame, text="Código Fuente (Python):", style="TLabel").grid(row=0, column=0, sticky="w")
        
        # Selector de Problemas
        self.problems = {
            "Seleccionar un problema...": None,
            "Problema 1: Promedio": "tests/problem1_student.py",
            "Problema 2: Inventario": "tests/problem2_inventory.py",
            "Problema 3: Cadenas": "tests/problem3_strings.py",
            "Problema 4: Factorial": "tests/problem4_factorial.py"
        }
        
        self.problem_var = tk.StringVar()
        self.problem_selector = ttk.Combobox(frame, textvariable=self.problem_var, values=list(self.problems.keys()), state="readonly", width=30)
        self.problem_selector.current(0)
        self.problem_selector.grid(row=0, column=1, sticky="e", padx=5)
        self.problem_selector.bind("<<ComboboxSelected>>", self.load_problem)
        
        self.python_input = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=40, height=20, font=("Courier New", 10))
        self.python_input.grid(row=1, column=0, sticky="nsew", padx=2, pady=2)
        
        # Cargar un ejemplo por defecto (Problema 4: Factorial)
        example_code = """
def factorial(n):
    # Problema 4: Factorial con Recursión
    if n == 0:
        return 1
    else:
        # Nota: La llamada recursiva es compleja de traducir en este ejemplo básico.
        return n * factorial(n - 1) 

# Bloque principal para la prueba
x = 5
result = factorial(x)
# print(result)
"""
        self.python_input.insert(tk.END, example_code.strip())

    def _create_output_section(self, parent, column, title, attribute_name):
        """Crea un widget de salida para el código IR o MIPS."""
        frame = ttk.Frame(parent)
        frame.grid(row=1, column=column, sticky="nsew", padx=5, pady=5)
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        ttk.Label(frame, text=title, style="TLabel").grid(row=0, column=0, sticky="w")
        
        text_widget = scrolledtext.ScrolledText(frame, wrap=tk.WORD, width=40, height=20, font=("Courier New", 10), state='disabled')
        text_widget.grid(row=1, column=0, sticky="nsew", padx=2, pady=2)
        
        setattr(self, attribute_name, text_widget) # Almacena el widget como un atributo de la clase

    def _create_emulator_instructions(self, parent):
        """Muestra la guía para el emulador."""
        frame = ttk.Frame(parent, borderwidth=2, relief="groove")
        frame.grid(row=4, column=0, columnspan=3, sticky="ew", padx=5, pady=10)
        
        ttk.Label(frame, text="Guía de Verificación:", font=("Arial", 10, "underline")).pack(pady=(5, 2))
        ttk.Label(frame, justify=tk.LEFT, text=(
            "1. Copie el Código Máquina (Ensamblador MIPS) generado.\n"
            "2. Pegue el código en un emulador MIPS en línea (ej. RARS o QtSpim web).\n"
            "3. Ejecute el programa en el emulador para verificar la correcta traducción y ejecución."
        )).pack(padx=10, pady=(0, 5), anchor="w")

    def run_translation(self):
        """Función llamada por el botón para iniciar el proceso de traducción."""
        self.status_label.config(text="Iniciando traducción...", foreground="orange")
        self.clear_outputs()

        # Obtener el código de entrada
        python_code = self.python_input.get("1.0", tk.END).strip()

        if not python_code:
            self.status_label.config(text="Por favor, ingrese código Python.", foreground="red")
            return

        # Llamar al motor de traducción (src/main_translator.py)
        problem_id = self.problem_var.get()
        ir_code, mips_code = translate(python_code, problem_id)

        # Mostrar resultados
        self.update_output(self.ir_output, ir_code)
        self.update_output(self.mips_output, mips_code)

        if "TRADUCCIÓN FALLIDA" in mips_code:
            self.status_label.config(text="❌ ¡Traducción fallida! Revise los errores.", foreground="red")
        else:
            self.status_label.config(text="✅ Traducción completada con éxito. ¡Revise el MIPS!", foreground="green")

    def update_output(self, text_widget, content):
        """Actualiza el contenido de un widget de salida de texto."""
        text_widget.config(state='normal')
        text_widget.delete("1.0", tk.END)
        text_widget.insert(tk.END, content)
        text_widget.config(state='disabled')

    def clear_outputs(self):
        """Limpia las áreas de salida."""
        self.update_output(self.ir_output, "")
        self.update_output(self.mips_output, "")

    def load_problem(self, event=None):
        """Carga el código del problema seleccionado en el área de entrada."""
        selection = self.problem_var.get()
        file_path = self.problems.get(selection)
        
        if file_path:
            try:
                # Asumiendo que 'tests' está en el directorio raíz del proyecto
                # Ajustar la ruta si es necesario dependiendo de desde dónde se ejecuta run_app.py
                full_path = os.path.abspath(file_path)
                
                if not os.path.exists(full_path):
                     # Intentar ruta relativa si la absoluta falla o si se ejecuta desde otro lado
                     full_path = os.path.join(os.getcwd(), file_path)

                with open(full_path, "r", encoding="utf-8") as f:
                    code = f.read()
                
                self.python_input.delete("1.0", tk.END)
                self.python_input.insert(tk.END, code)
                self.status_label.config(text=f"Cargado: {selection}", foreground="blue")
                # Limpiar salidas anteriores al cambiar de problema
                self.clear_outputs()
                
            except Exception as e:
                self.status_label.config(text=f"Error al cargar archivo: {e}", foreground="red")
        else:
            # Si selecciona "Seleccionar un problema...", no hacer nada o limpiar
            pass

if __name__ == '__main__':
    # Este bloque solo se usa para probar la GUI sin el archivo run_app.py
    # En el proyecto final, la ejecución se hará desde run_app.py
    root = tk.Tk()
    app = TranslatorGUI(root)
    root.mainloop()