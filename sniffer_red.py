import os
import sys
import threading
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
import datetime
from scapy.all import sniff, wrpcap, TCP, UDP, IP, Raw

from estilos import *

# Verificar permisos de root solo en sistemas Unix/Linux
if os.name != 'nt':
    try:
        if os.geteuid() != 0:
            print("=" * 60)
            print("❌ ERROR DE PERMISOS DETECTADO ❌")
            print("El Sniffer requiere permisos de superusuario (root).")
            print("Por favor, ejecuta el script usando el comando:")
            print("sudo python3 index.py")
            print("=" * 60)
            sys.exit(1)
    except AttributeError:
        pass

class SnifferApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sniffer de Red - Intercepción Global")
        self.root.geometry("850x650")
        self.root.configure(padx=20, pady=20, bg=BG_MAIN)
        
        self.is_sniffing = False
        self.captured_packets = []
        
        # Status details
        self.status_var = tk.StringVar()
        self.status_var.set("[>] STATUS: Standby. Awaiting interception orders...")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.FLAT, anchor=tk.W, bg="#001a00", fg=FG_NORM, font=("Consolas", 9))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(5,0))

        # --- UI Elements ---
        tk.Label(self.root, text="[~] MODULE: Network Traffic Interceptor", font=FONT_TITLE, bg=BG_MAIN, fg=FG_NORM).pack(pady=(0, 5))
        tk.Label(self.root, text="Demonstration: Plain Text vs Encrypted Protocols", font=("Consolas", 10, "italic"), bg=BG_MAIN, fg="#00cc00").pack(pady=(0, 15))

        # Buttons Framework
        btn_frame = tk.Frame(self.root, bg=BG_MAIN)
        btn_frame.pack(fill=tk.X, pady=(0, 15))

        self.btn_start = tk.Button(btn_frame, text="▶ ENGAGE SNIFFING", command=self.start_sniffing, width=20, bg=HL_COLOR, fg=FG_NORM, font=("Consolas", 11, "bold"), activebackground=FG_NORM, activeforeground=BG_MAIN, relief=tk.FLAT, pady=3)
        self.btn_start.pack(side=tk.LEFT, padx=10)

        self.btn_stop = tk.Button(btn_frame, text="⏹ HALT & EXFILTRATE", command=self.stop_sniffing, width=20, bg=BTN_DANGER, fg=FG_DANGER, font=("Consolas", 11, "bold"), activebackground=FG_DANGER, activeforeground=BG_MAIN, relief=tk.FLAT, state=tk.DISABLED, pady=3)
        self.btn_stop.pack(side=tk.LEFT, padx=10)

        # Output Log area
        tk.Label(self.root, text="LIVE INTERCEPT DATA FEED:", font=FONT_MAIN, bg=BG_MAIN, fg=FG_NORM).pack(anchor=tk.W)
        
        self.log_area = ScrolledText(self.root, font=("Consolas", 10), state='disabled', bg=BG_DARK, fg=FG_NORM, insertbackground=FG_NORM, relief=tk.SOLID, highlightbackground=HL_COLOR, highlightthickness=1)
        self.log_area.pack(fill=tk.BOTH, expand=True)
        
        # Tags for colored text
        self.log_area.tag_config("danger", foreground=FG_DANGER, font=("Consolas", 10, "bold")) 
        self.log_area.tag_config("secure", foreground=FG_SECURE)
        self.log_area.tag_config("system", foreground="#00e6e6", font=("Consolas", 10, "italic"))

    def log(self, message, tag=None):
        self.log_area.config(state='normal')
        if tag:
            self.log_area.insert(tk.END, message + "\n", tag)
        else:
            self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')
        
    def clear_log(self):
        self.log_area.config(state='normal')
        self.log_area.delete('1.0', tk.END)
        self.log_area.config(state='disabled')

    def process_packet(self, packet):
        self.captured_packets.append(packet)
        
        if IP in packet:
            src = packet[IP].src
            dst = packet[IP].dst
            
            if TCP in packet:
                sport = packet[TCP].sport
                dport = packet[TCP].dport
                
                if packet.haslayer(Raw):
                    raw_data = packet[Raw].load
                    try:
                        text_data = raw_data.decode('utf-8', errors='ignore').strip()
                        if len(text_data) > 5 and any(c.isalpha() for c in text_data):
                            msg = f" \n[!!!] CRITICAL: PLAIN TEXT INTERCEPTED [{src}:{sport} -> {dst}:{dport}] [!!!]\nPAYLOAD: {text_data[:200]}...\n--------------------------------------------------------------"
                            self.root.after(0, self.log, msg, "danger")
                            return
                    except Exception:
                        pass
                
                if sport in [443, 22] or dport in [443, 22]:
                    msg = f"[*] {datetime.datetime.now().strftime('%H:%M:%S')} | SECURE / ENCRYPTED ({src}:{sport} -> {dst}:{dport})"
                    self.root.after(0, self.log, msg, "secure")
                else:
                    msg = f"[.] {datetime.datetime.now().strftime('%H:%M:%S')} | TCP Packet ({src}:{sport} -> {dst}:{dport})"
                    self.root.after(0, self.log, msg)

    def should_stop(self, packet):
        return not self.is_sniffing

    def sniff_worker(self):
        try:
            sniff(prn=self.process_packet, stop_filter=self.should_stop, store=0)
        except Exception as e:
            self.root.after(0, self.log, f"\n[!] CRITICAL ERROR: {str(e)}", "danger")
        finally:
            self.root.after(0, self.finalize_capture)

    def start_sniffing(self):
        self.clear_log()
        self.captured_packets.clear()
        self.is_sniffing = True
        
        self.btn_start.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        self.status_var.set("[>] INTERCEPT MODE: PROMISCUOUS ACTIVE. LISTENING...")
        self.log("=== ROOT PROTOCOLS ENGAGED. STARTING INTERCEPTION ===", "system")
        self.log("TIP: Generate insecure HTTP/FTP traffic in browser to catch plain text data.\n", "system")
        
        thread = threading.Thread(target=self.sniff_worker, daemon=True)
        thread.start()

    def stop_sniffing(self):
        self.is_sniffing = False
        self.btn_stop.config(state=tk.DISABLED)
        self.status_var.set("[>] HALTING OPERATION. Dumping captured buffers...")

    def finalize_capture(self):
        self.btn_start.config(state=tk.NORMAL)
        self.log("\n=== INTERCEPTION HALTED ===", "system")
        
        if len(self.captured_packets) == 0:
            self.status_var.set("[>] STATUS: Halt complete. 0 packets intercepted.")
            return

        pcap_file = "paquetes_interceptados.pcap"
        txt_file = "informe_sniffing.txt"
        
        # 1. Save to .pcap 
        try:
            wrpcap(pcap_file, self.captured_packets)
            self.log(f"[+] PCAP BINARY EXFILTRATED TO: {pcap_file}", "secure")
        except Exception as e:
            self.log(f"[-] FATAL I/O ERROR (PCAP): {e}", "danger")

        # 2. Save text log
        try:
            with open(txt_file, 'w', encoding='utf-8') as f:
                f.write(f"TRAFFIC INTERCEPTION DUMP - {datetime.datetime.now()}\n")
                f.write(f"TOTAL PACKETS: {len(self.captured_packets)}\n")
                f.write("="*60 + "\n\n")
                raw_log = self.log_area.get('1.0', tk.END)
                f.write(raw_log)
            self.log(f"[+] PLAINTEXT REPORT EXFILTRATED TO: {txt_file}", "secure")
            
            messagebox.showinfo("Operation Success", f"EXFILTRATION SUCCESSFUL.\nIntercepted {len(self.captured_packets)} packets.\nFiles ready:\n- {pcap_file}\n- {txt_file}")
            
        except Exception as e:
            self.log(f"[-] FATAL I/O ERROR (TXT): {e}", "danger")

        self.status_var.set(f"[>] STATUS: Dump finished. {len(self.captured_packets)} packets stored locally for remote pull.")

if __name__ == "__main__":
    if "sudo" not in os.environ.get("SUDO_COMMAND", "") and os.geteuid() != 0:
        pass
        
    root = tk.Tk()
    app = SnifferApp(root)
    root.mainloop()
