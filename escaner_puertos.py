import tkinter as tk
from tkinter import simpledialog, messagebox
from tkinter.scrolledtext import ScrolledText
import socket
import concurrent.futures
import threading

from estilos import *

class PortScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Escáner de Puertos - Hacking Ético")
        self.root.geometry("650x550")
        self.root.configure(padx=20, pady=20, bg=BG_MAIN)
        
        self.scanning = False

        # Status details
        self.status_var = tk.StringVar()
        self.status_var.set("[>] Sistema en espera...")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.FLAT, anchor=tk.W, bg="#001a00", fg=FG_NORM, font=("Consolas", 9))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(5,0))

        # --- UI Elements ---
        tk.Label(self.root, text="[~] MODULE: Escáner de Puertos Lógicos", font=FONT_TITLE, bg=BG_MAIN, fg=FG_NORM).pack(pady=(0, 15))

        # Target IP Framework
        target_frame = tk.Frame(self.root, bg=BG_MAIN)
        target_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(target_frame, text="TARGET IP / HOST:", font=FONT_MAIN, bg=BG_MAIN, fg=FG_NORM).pack(side=tk.LEFT)
        self.ip_entry = tk.Entry(target_frame, font=FONT_MAIN, bg=BG_DARK, fg=FG_NORM, insertbackground=FG_NORM, relief=tk.SOLID, highlightbackground=HL_COLOR, highlightcolor=FG_NORM, highlightthickness=1)
        self.ip_entry.insert(0, "127.0.0.1")
        self.ip_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # Buttons Framework
        btn_frame = tk.Frame(self.root, bg=BG_MAIN)
        btn_frame.pack(fill=tk.X, pady=(0, 15))

        self.btn_specific = tk.Button(btn_frame, text="1. Pto. Particular", command=self.do_specific_port, width=18, bg=HL_COLOR, fg=FG_NORM, font=("Consolas", 10, "bold"), activebackground=FG_NORM, activeforeground=BG_MAIN, relief=tk.FLAT)
        self.btn_specific.grid(row=0, column=0, padx=5, pady=5)

        self.btn_range = tk.Button(btn_frame, text="2. Rango Puertos", command=self.do_range_ports, width=18, bg=HL_COLOR, fg=FG_NORM, font=("Consolas", 10, "bold"), activebackground=FG_NORM, activeforeground=BG_MAIN, relief=tk.FLAT)
        self.btn_range.grid(row=0, column=1, padx=5, pady=5)

        self.btn_total = tk.Button(btn_frame, text="3. Todos (65535)", command=self.do_total_ports, width=18, bg="#4A0404", fg="#ff4d4d", font=("Consolas", 10, "bold"), activebackground="#ff4d4d", activeforeground=BG_MAIN, relief=tk.FLAT)
        self.btn_total.grid(row=0, column=2, padx=5, pady=5)

        # Output Log area
        tk.Label(self.root, text="DATA OUTPUT:", font=FONT_MAIN, bg=BG_MAIN, fg=FG_NORM).pack(anchor=tk.W)
        self.log_area = ScrolledText(self.root, font=("Consolas", 10), state='disabled', bg=BG_DARK, fg=FG_NORM, insertbackground=FG_NORM, relief=tk.SOLID, highlightbackground=HL_COLOR, highlightcolor=FG_NORM, highlightthickness=1)
        self.log_area.pack(fill=tk.BOTH, expand=True)

    def log(self, message):
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')
        
    def clear_log(self):
        self.log_area.config(state='normal')
        self.log_area.delete('1.0', tk.END)
        self.log_area.config(state='disabled')

    def check_port(self, ip, port):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.5)
        try:
            result = sock.connect_ex((ip, port))
            return port, result == 0
        except Exception:
            return port, False
        finally:
            sock.close()

    def do_scan(self, ip, ports_to_scan, only_open=False):
        self.scanning = True
        self.status_var.set(f"[>] EXECUTING: Scanning {len(ports_to_scan)} ports on {ip}...")
        self.btn_specific.config(state=tk.DISABLED)
        self.btn_range.config(state=tk.DISABLED)
        self.btn_total.config(state=tk.DISABLED)
        
        open_ports_found = 0
        total_scanned = 0

        def scan_worker():
            nonlocal open_ports_found, total_scanned
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
                future_to_port = {executor.submit(self.check_port, ip, port): port for port in ports_to_scan}
                for future in concurrent.futures.as_completed(future_to_port):
                    port, is_open = future.result()
                    total_scanned += 1
                    
                    if is_open:
                        open_ports_found += 1
                        self.log(f"[+] ¡PORT {port} OPEN!")
                    elif not only_open:
                        self.log(f"[-] Port {port} closed")
                            
                    if total_scanned % 100 == 0 or total_scanned == len(ports_to_scan):
                        self.root.after(0, self.status_var.set, f"[>] PROGRESS: {total_scanned}/{len(ports_to_scan)} scanned...")

            completion_msg = f"[!] SCAN COMPLETE. {open_ports_found} open ports found."
            self.root.after(0, self.log, "\n" + "-"*40)
            self.root.after(0, self.log, completion_msg)
            self.root.after(0, self.status_var.set, completion_msg)
            
            self.root.after(0, self.btn_specific.config, {'state': tk.NORMAL})
            self.root.after(0, self.btn_range.config, {'state': tk.NORMAL})
            self.root.after(0, self.btn_total.config, {'state': tk.NORMAL})
            self.scanning = False

        threading.Thread(target=scan_worker, daemon=True).start()

    def get_target_ip(self):
        ip = self.ip_entry.get().strip()
        if not ip:
            messagebox.showerror("Error", "Enter a valid Target IP.")
            return None
        return ip

    def do_specific_port(self):
        if self.scanning: return
        ip = self.get_target_ip()
        if not ip: return
        
        # custom root dialog styling is hard, standard askstring is used
        port_str = simpledialog.askstring("Target Port", "Enter port (e.g., 80):")
        if not port_str: return
        
        try:
            port = int(port_str)
            if port < 1 or port > 65535: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid Port (1-65535).")
            return

        self.clear_log()
        self.log(f"[*] Initializing single scan: Port {port} @ {ip}...\n")
        self.do_scan(ip, [port], only_open=False)

    def do_range_ports(self):
        if self.scanning: return
        ip = self.get_target_ip()
        if not ip: return
        range_str = simpledialog.askstring("Port Range", "Enter range (e.g., 20-80):")
        if not range_str: return
        
        try:
            start_p, end_p = map(int, range_str.split('-'))
            if start_p < 1 or end_p > 65535 or start_p > end_p: raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Invalid range (e.g. 20-80).")
            return

        self.clear_log()
        self.log(f"[*] Initializing range scan: {start_p}-{end_p} @ {ip}...\n[*] FILTER: ONLY OPEN VISIBLE\n")
        self.do_scan(ip, list(range(start_p, end_p + 1)), only_open=True)

    def do_total_ports(self):
        if self.scanning: return
        ip = self.get_target_ip()
        if not ip: return
        if not messagebox.askyesno("Total Scan", "Proceed with 65535 port scan?"): return
        
        self.clear_log()
        self.log(f"[*] Initializing full stealth scan @ {ip}...\n[*] FILTER: ONLY OPEN VISIBLE\n")
        self.do_scan(ip, list(range(1, 65536)), only_open=True)

if __name__ == "__main__":
    root = tk.Tk()
    app = PortScannerApp(root)
    root.mainloop()
