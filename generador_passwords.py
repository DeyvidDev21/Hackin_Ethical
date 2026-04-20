import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
import string
import secrets

from estilos import *

class PasswordGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Contraseñas Seguras")
        self.root.geometry("550x450")
        self.root.configure(padx=20, pady=20, bg=BG_MAIN)

        # Status details
        self.status_var = tk.StringVar()
        self.status_var.set("[>] System init. Ready to generate.")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.FLAT, anchor=tk.W, bg="#001a00", fg=FG_NORM, font=("Consolas", 9))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(5,0))

        tk.Label(self.root, text="[~] MODULE: Generador de Keys/Contraseñas", font=FONT_TITLE, bg=BG_MAIN, fg=FG_NORM).pack(pady=(0, 15))

        # Inputs frame
        input_frame = tk.Frame(self.root, bg=BG_MAIN)
        input_frame.pack(fill=tk.X, pady=10)

        # Quantity
        tk.Label(input_frame, text="PASSWORDS TO GENERATE:", font=FONT_MAIN, bg=BG_MAIN, fg=FG_NORM).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.qty_spinbox = tk.Spinbox(input_frame, from_=1, to=1000, width=10, font=FONT_MAIN, bg=BG_DARK, fg=FG_NORM, insertbackground=FG_NORM, buttonbackground=BG_MAIN, relief=tk.SOLID, highlightbackground=HL_COLOR)
        self.qty_spinbox.grid(row=0, column=1, padx=10, pady=5)

        # Length
        tk.Label(input_frame, text="LENGTH (Min: 8):", font=FONT_MAIN, bg=BG_MAIN, fg=FG_NORM).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.len_spinbox = tk.Spinbox(input_frame, from_=8, to=128, width=10, font=FONT_MAIN, bg=BG_DARK, fg=FG_NORM, insertbackground=FG_NORM, buttonbackground=BG_MAIN, relief=tk.SOLID, highlightbackground=HL_COLOR)
        self.len_spinbox.grid(row=1, column=1, padx=10, pady=5)

        # Generate Button
        btn_gen = tk.Button(self.root, text="EXECUTE GENERATION", command=self.generate_passwords, bg=HL_COLOR, fg=FG_NORM, font=("Consolas", 11, "bold"), activebackground=FG_NORM, activeforeground=BG_MAIN, relief=tk.FLAT, pady=5)
        btn_gen.pack(fill=tk.X, pady=15)

        # Output text
        tk.Label(self.root, text="DATA OUTPUT:", font=FONT_MAIN, bg=BG_MAIN, fg=FG_NORM).pack(anchor=tk.W)
        self.pass_log_area = ScrolledText(self.root, font=("Consolas", 11), state='disabled', bg=BG_DARK, fg=FG_NORM, insertbackground=FG_NORM, relief=tk.SOLID, highlightbackground=HL_COLOR, highlightthickness=1)
        self.pass_log_area.pack(fill=tk.BOTH, expand=True)

    def _generate_single_password(self, length):
        # Guarantee at least one of each required type
        chars_pw = [
            secrets.choice(string.ascii_lowercase),
            secrets.choice(string.ascii_uppercase),
            secrets.choice(string.digits),
            secrets.choice(string.punctuation)
        ]
        
        # Fill the rest randomly
        all_chars = string.ascii_letters + string.digits + string.punctuation
        for _ in range(length - 4):
            chars_pw.append(secrets.choice(all_chars))
            
        # cryptographically secure shuffle
        secure_random = secrets.SystemRandom()
        secure_random.shuffle(chars_pw)
        return "".join(chars_pw)

    def generate_passwords(self):
        try:
            qty = int(self.qty_spinbox.get())
            length = int(self.len_spinbox.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid syntax. Try integers.")
            return

        if qty <= 0:
            messagebox.showerror("Error", "Quantity must be > 0.")
            return
            
        if length < 8:
            messagebox.showerror("Error", "Security restriction: Min length is 8.")
            # Auto-correct the length spinbox
            self.len_spinbox.delete(0, 'end')
            self.len_spinbox.insert(0, '8')
            return

        self.pass_log_area.config(state='normal')
        self.pass_log_area.delete('1.0', tk.END)

        for i in range(qty):
            pwd = self._generate_single_password(length)
            self.pass_log_area.insert(tk.END, f"{pwd}\n")

        self.pass_log_area.config(state='disabled')
        self.status_var.set(f"[>] SUCCESS: {qty} secure keys generated. Lenght: {length}.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()
