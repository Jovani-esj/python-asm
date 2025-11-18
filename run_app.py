# run_app.py
import tkinter as tk
from gui.translator_gui import TranslatorGUI

# Nota: El mensaje de éxito se incluye automáticamente en la respuesta de la GUI.

if __name__ == "__main__":
    # Inicializa la ventana principal de Tkinter
    root = tk.Tk()
    # Instancia y corre la aplicación de la interfaz gráfica
    app = TranslatorGUI(root)
    root.mainloop()