# gui/translator_gui.py
import tkinter as tk
import os
from tkinter import ttk, scrolledtext
from src.main_translator import translate

class TranslatorGUI:
    def __init__(self, master):
        self.master = master
        master.title("PyCodeTranslate")
        master.geometry("1280x850")
        
        # --- macOS / iOS Light Theme Configuration ---
        self.colors = {
            "bg_window": "#F5F5F7",     # macOS Window Background (Light Gray)
            "bg_content": "#FFFFFF",    # White content areas
            "fg_primary": "#1D1D1F",    # Primary text (Almost Black)
            "fg_secondary": "#86868B",  # Secondary text (Gray)
            "accent": "#007AFF",        # iOS Blue
            "accent_hover": "#0051A8",  # Darker blue for hover
            "border": "#D1D1D6",        # Light border
            "success": "#34C759",       # iOS Green
            "error": "#FF3B30",         # iOS Red
            "code_bg": "#FAFAFA",       # Very light gray for code
            "code_fg": "#333333"        # Dark gray for code text
        }
        
        master.configure(bg=self.colors["bg_window"])
        
        style = ttk.Style()
        style.theme_use('clam') 
        
        # General Styles
        style.configure("TFrame", background=self.colors["bg_window"])
        
        # Labels
        style.configure("TLabel", 
                        background=self.colors["bg_window"], 
                        foreground=self.colors["fg_primary"], 
                        font=("Segoe UI", 10))
        
        style.configure("Title.TLabel", 
                        background=self.colors["bg_window"], 
                        foreground=self.colors["fg_primary"], 
                        font=("Segoe UI", 24, "bold"))
        
        style.configure("Subtitle.TLabel", 
                        background=self.colors["bg_window"], 
                        foreground=self.colors["fg_secondary"], 
                        font=("Segoe UI", 12))

        # Buttons (iOS Style - Flat Blue)
        style.configure("TButton", 
                        font=("Segoe UI", 11, "bold"),
                        background=self.colors["accent"],
                        foreground="white",
                        borderwidth=0,
                        focuscolor="none")
        
        style.map("TButton", 
                  background=[('active', self.colors["accent_hover"]), ('pressed', self.colors["accent_hover"])],
                  foreground=[('active', 'white')])
        
        # Combobox
        style.configure("TCombobox", 
                        fieldbackground=self.colors["bg_content"],
                        background=self.colors["bg_content"],
                        foreground=self.colors["fg_primary"],
                        arrowcolor=self.colors["accent"],
                        borderwidth=1,
                        relief="flat")
        
        # --- Layout ---
        
        # Main Container with padding
        main_frame = ttk.Frame(master, padding="30")
        main_frame.pack(fill="both", expand=True)
        
        # Header Section
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=(0, 25))
        
        ttk.Label(header_frame, text="PyCodeTranslate", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header_frame, text="Traductor de Python a Ensamblador x86-64", style="Subtitle.TLabel").pack(anchor="w")

        # Content Grid
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill="both", expand=True)
        content_frame.columnconfigure(0, weight=1)
        content_frame.columnconfigure(1, weight=1)
        content_frame.columnconfigure(2, weight=1)
        content_frame.rowconfigure(0, weight=1)

        # 1. Input Section
        self._create_card(content_frame, 0, "Código Fuente (Python)", self._create_input_content)

        # 2. Output IR
        self._create_card(content_frame, 1, "Código Intermedio (TAC)", lambda p: self._create_output_content(p, "ir_output"))

        # 3. Output Assembly
        self._create_card(content_frame, 2, "Código Máquina (NASM)", lambda p: self._create_output_content(p, "mips_output"))

        # Footer / Actions
        footer_frame = ttk.Frame(main_frame, padding=(0, 20, 0, 0))
        footer_frame.pack(fill="x")
        
        # Translate Button
        self.translate_btn = ttk.Button(footer_frame, text="Traducir Código", command=self.run_translation, cursor="hand2")
        self.translate_btn.pack(side="right", padx=10, ipadx=20, ipady=5)
        
        # Status
        self.status_label = tk.Label(footer_frame, text="Listo.", font=("Segoe UI", 10), 
                                     bg=self.colors["bg_window"], fg=self.colors["fg_secondary"])
        self.status_label.pack(side="left", fill="x", expand=True, anchor="w")

        # Instructions (Subtle)
        self._create_emulator_instructions(main_frame)

    def _create_card(self, parent, col, title, content_factory):
        """Creates a white card-like container."""
        # Border Frame
        card = tk.Frame(parent, bg=self.colors["border"], padx=1, pady=1) 
        card.grid(row=0, column=col, sticky="nsew", padx=10, pady=10)
        
        # Inner white frame
        inner = tk.Frame(card, bg=self.colors["bg_content"])
        inner.pack(fill="both", expand=True)
        
        # Title
        lbl_title = tk.Label(inner, text=title, font=("Segoe UI", 11, "bold"), 
                             bg=self.colors["bg_content"], fg=self.colors["fg_primary"])
        lbl_title.pack(anchor="w", padx=20, pady=(20, 10))
        
        # Content
        content_frame = tk.Frame(inner, bg=self.colors["bg_content"])
        content_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        content_factory(content_frame)

    def _create_input_content(self, parent):
        # Problem Selector
        self.problems = {
            "Seleccionar un problema...": None,
            "Problema 1: Promedio": "tests/problem1_student.py",
            "Problema 2: Inventario": "tests/problem2_inventory.py",
            "Problema 3: Cadenas": "tests/problem3_strings.py",
            "Problema 4: Factorial": "tests/problem4_factorial.py"
        }
        self.problem_var = tk.StringVar()
        self.problem_selector = ttk.Combobox(parent, textvariable=self.problem_var, values=list(self.problems.keys()), state="readonly")
        self.problem_selector.current(0)
        self.problem_selector.pack(fill="x", pady=(0, 10))
        self.problem_selector.bind("<<ComboboxSelected>>", self.load_problem)
        
        # Editor
        self.python_input = self._create_editor(parent)
        
        # Load default
        example_code = """
def factorial(n):
    # Problema 4: Factorial con Recursión
    if n == 0:
        return 1
    else:
        return n * factorial(n - 1) 

x = 5
result = factorial(x)
"""
        self.python_input.insert(tk.END, example_code.strip())

    def _create_output_content(self, parent, attr_name):
        editor = self._create_editor(parent, readonly=True)
        setattr(self, attr_name, editor)

    def _create_editor(self, parent, readonly=False):
        state = 'disabled' if readonly else 'normal'
        editor = scrolledtext.ScrolledText(parent, wrap=tk.WORD, 
                                           font=("Consolas", 10),
                                           bg=self.colors["code_bg"],
                                           fg=self.colors["code_fg"],
                                           borderwidth=0,
                                           highlightthickness=0,
                                           state=state)
        editor.pack(fill="both", expand=True)
        return editor

    def _create_emulator_instructions(self, parent):
        frame = tk.Frame(parent, bg=self.colors["bg_window"])
        frame.pack(fill="x", pady=10, padx=10)
        
        text = "Tip: Copie el código NASM generado y ejecútelo en un entorno Linux/WSL o emulador compatible."
        tk.Label(frame, text=text, font=("Segoe UI", 9), fg=self.colors["fg_secondary"], bg=self.colors["bg_window"]).pack()

    def run_translation(self):
        """Función llamada por el botón para iniciar el proceso de traducción."""
        self.status_label.config(text="Procesando...", fg=self.colors["accent"])
        self.clear_outputs()

        # Obtener el código de entrada
        python_code = self.python_input.get("1.0", tk.END).strip()

        if not python_code:
            self.status_label.config(text="⚠ Por favor, ingrese código Python.", fg=self.colors["error"])
            return

        self.master.update_idletasks() 
        
        try:
            problem_id = self.problem_var.get()
            ir_code, mips_code = translate(python_code, problem_id)

            # Mostrar resultados
            self.update_output(self.ir_output, ir_code)
            self.update_output(self.mips_output, mips_code)

            if "TRADUCCIÓN FALLIDA" in mips_code:
                self.status_label.config(text="❌ Traducción fallida.", fg=self.colors["error"])
            else:
                self.status_label.config(text="✅ Traducción completada con éxito.", fg=self.colors["success"])
        except Exception as e:
            self.status_label.config(text=f"❌ Error interno: {str(e)}", fg=self.colors["error"])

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
                full_path = os.path.abspath(file_path)
                if not os.path.exists(full_path):
                     full_path = os.path.join(os.getcwd(), file_path)

                with open(full_path, "r", encoding="utf-8") as f:
                    code = f.read()
                
                self.python_input.delete("1.0", tk.END)
                self.python_input.insert(tk.END, code)
                self.status_label.config(text=f"Archivo cargado: {selection}", fg=self.colors["accent"])
                self.clear_outputs()
                
            except Exception as e:
                self.status_label.config(text=f"Error al cargar archivo: {e}", fg=self.colors["error"])
        else:
            pass

if __name__ == '__main__':
    root = tk.Tk()
    app = TranslatorGUI(root)
    root.mainloop()