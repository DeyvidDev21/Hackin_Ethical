import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os

from estilos import *

class IndexApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Herramientas de Ciberseguridad - Hub de Control")
        self.root.geometry("700x600")
        self.root.configure(padx=20, pady=20, bg=BG_MAIN)
        
        # Obtener la ruta del directorio actual
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Almacenar referencias de procesos/ventanas
        self.processes = []
        
        # Verificar permisos de root
        self.is_root = False
        if os.name != 'nt':
            try:
                self.is_root = os.geteuid() == 0
            except AttributeError:
                self.is_root = True  # En Windows, permitir
        else:
            self.is_root = True  # En Windows, permitir
        
        # Status details
        self.status_var = tk.StringVar()
        self.status_var.set("[>] Sistema de Control Activo - Selecciona un módulo")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.FLAT, anchor=tk.W, bg="#001a00", fg=FG_NORM, font=("Consolas", 9))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(5,0))

        # --- TITULO PRINCIPAL ---
        tk.Label(self.root, text="[⚡] CENTRO DE CONTROL - CIBERSEGURIDAD", font=FONT_TITLE, bg=BG_MAIN, fg=FG_NORM).pack(pady=(0, 10))
        tk.Label(self.root, text="Selecciona un módulo para comenzar", font=("Consolas", 11, "italic"), bg=BG_MAIN, fg="#00cc66").pack(pady=(0, 30))

        # --- FRAME DE MÓDULOS ---
        modules_frame = tk.Frame(self.root, bg=BG_MAIN)
        modules_frame.pack(fill=tk.BOTH, expand=True)

        # Módulo 1: Escáner de Puertos
        self.create_module_box(
            modules_frame,
            row=0,
            icon="[🔍]",
            title="ESCÁNER DE PUERTOS",
            description="Análisis de puertos abiertos\nen hosts locales y remotos",
            btn_text="INICIAR ESCANEO",
            command=self.launch_port_scanner,
            color=HL_COLOR
        )

        # Módulo 2: Generador de Contraseñas
        self.create_module_box(
            modules_frame,
            row=1,
            icon="[🔐]",
            title="GENERADOR DE CLAVES",
            description="Generación de contraseñas\nseguras y criptográficamente fuertes",
            btn_text="GENERAR KEYS",
            command=self.launch_password_generator,
            color=HL_COLOR
        )

        # Módulo 3: Sniffer de Red
        sniffer_enabled = self.is_root
        self.create_module_box(
            modules_frame,
            row=2,
            icon="[📡]",
            title="INTERCEPTOR DE TRÁFICO",
            description="Captura y análisis de paquetes\nde red en tiempo real" + ("\n[Requiere: sudo python3 index.py]" if not sniffer_enabled else ""),
            btn_text="INICIAR CAPTURA",
            command=self.launch_sniffer if sniffer_enabled else self.show_sniffer_error,
            color=BTN_DANGER,
            text_color=FG_DANGER,
            enabled=sniffer_enabled
        )

        # --- FRAME DE CONTROLES GLOBALES ---
        control_frame = tk.Frame(self.root, bg=BG_MAIN)
        control_frame.pack(fill=tk.X, pady=(20, 0))

        btn_exit = tk.Button(control_frame, text="[×] SALIR DEL SISTEMA", command=self.exit_app, width=25, bg="#330000", fg="#ff6666", font=("Consolas", 10, "bold"), activebackground="#ff6666", activeforeground="#330000", relief=tk.FLAT, pady=5)
        btn_exit.pack(side=tk.RIGHT, padx=5)

    def create_module_box(self, parent, row, icon, title, description, btn_text, command, color, text_color=FG_NORM, enabled=True):
        """Crea un cuadro de módulo con información y botón"""
        
        # Frame del módulo
        module_frame = tk.Frame(parent, bg=BG_DARK, relief=tk.SOLID, bd=1, highlightbackground=color, highlightthickness=2)
        module_frame.pack(fill=tk.X, pady=10)
        
        # Frame interno para contenido
        inner_frame = tk.Frame(module_frame, bg=BG_DARK)
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Título con icono
        title_frame = tk.Frame(inner_frame, bg=BG_DARK)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(title_frame, text=icon, font=("Consolas", 12, "bold"), bg=BG_DARK, fg=color).pack(side=tk.LEFT, padx=(0, 10))
        tk.Label(title_frame, text=title, font=("Consolas", 12, "bold"), bg=BG_DARK, fg=text_color).pack(side=tk.LEFT)
        
        # Descripción
        tk.Label(inner_frame, text=description, font=("Consolas", 10), bg=BG_DARK, fg="#888888", justify=tk.LEFT).pack(anchor=tk.W, pady=(0, 15))
        
        # Botón de acción
        btn = tk.Button(
            inner_frame,
            text=btn_text,
            command=command,
            bg=color if enabled else "#333333",
            fg=text_color if enabled else "#666666",
            font=("Consolas", 10, "bold"),
            activebackground=text_color if enabled else "#333333",
            activeforeground=color if color != HL_COLOR else BG_MAIN,
            relief=tk.FLAT,
            padx=20,
            pady=8,
            state=tk.NORMAL if enabled else tk.DISABLED
        )
        btn.pack(anchor=tk.W)

    def launch_port_scanner(self):
        """Inicia el escáner de puertos"""
        try:
            from escaner_puertos import PortScannerApp
            new_window = tk.Toplevel(self.root)
            app = PortScannerApp(new_window)
            self.update_status("✓ Escáner de Puertos iniciado")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el escáner: {e}")
            self.update_status("✗ Error al iniciar escáner")

    def launch_password_generator(self):
        """Inicia el generador de contraseñas"""
        try:
            from generador_passwords import PasswordGeneratorApp
            new_window = tk.Toplevel(self.root)
            app = PasswordGeneratorApp(new_window)
            self.update_status("✓ Generador de Claves iniciado")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el generador: {e}")
            self.update_status("✗ Error al iniciar generador")

    def show_sniffer_error(self):
        """Muestra mensaje de error si no tiene permisos"""
        messagebox.showerror(
            "Permisos Insuficientes",
            "El Interceptor de Tráfico requiere permisos de superusuario (root).\n\n"
            "Por favor, cierra esta ventana y ejecuta:\n\n"
            "sudo python3 index.py"
        )

    def launch_sniffer(self):
        """Inicia el sniffer de red"""
        try:
            from sniffer_red import SnifferApp
            new_window = tk.Toplevel(self.root)
            app = SnifferApp(new_window)
            self.update_status("✓ Interceptor de Tráfico iniciado")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el sniffer: {e}")
            self.update_status("✗ Error al iniciar sniffer")

    def update_status(self, message):
        """Actualiza el mensaje de estado"""
        self.status_var.set(f"[>] {message}")

    def exit_app(self):
        """Cierra la aplicación"""
        if messagebox.askokcancel("Salir", "¿Cerrar todas las herramientas?"):
            self.root.quit()
            self.root.destroy()

def main():
    root = tk.Tk()
    app = IndexApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
