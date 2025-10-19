from __future__ import annotations

import os
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

from . import ALPHABET
from .crypto import decrypt, encrypt
from .utils import ensure_log_config, normalize_seed, timestamp_human


APP_NAME = "CipherMorph - Encriptador Metamórfico Visual"


def resource_path(rel_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, rel_path)
    return os.path.join(os.path.abspath(os.path.dirname(__file__)), "..", "..", rel_path)


class Splash(tk.Toplevel):
    def __init__(self, master: tk.Tk):
        super().__init__(master)
        self.title("Cargando CipherMorph...")
        self.geometry("420x200")
        self.resizable(False, False)
        self.overrideredirect(True)
        self.configure(bg="#0b132b")
        center_window(self)
        label = tk.Label(self, text="CipherMorph", fg="#f5f6fa", bg="#0b132b", font=("Segoe UI", 22, "bold"))
        label.pack(pady=18)
        sub = tk.Label(self, text="Encriptador Metamórfico Visual", fg="#b0bec5", bg="#0b132b", font=("Segoe UI", 11))
        sub.pack()
        self.pb = ttk.Progressbar(self, mode="indeterminate")
        self.pb.pack(fill="x", padx=28, pady=22)
        self.after(1200, self.destroy)
        self.pb.start(12)


def center_window(win: tk.Tk | tk.Toplevel):
    win.update_idletasks()
    w = win.winfo_width()
    h = win.winfo_height()
    x = (win.winfo_screenwidth() // 2) - (w // 2)
    y = (win.winfo_screenheight() // 2) - (h // 2)
    win.geometry(f"{w}x{h}+{x}+{y}")


class CipherMorphApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        ensure_log_config()
        self.title(APP_NAME)
        self.geometry("860x600")
        self.minsize(780, 520)
        try:
            self.iconbitmap(default=resource_path(os.path.join("assets", "ciphermorph.ico")))
        except Exception:
            pass

        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except Exception:
            pass

        self._build_menu()
        self._build_main()

    def _build_menu(self):
        menubar = tk.Menu(self)
        m_archivo = tk.Menu(menubar, tearoff=0)
        m_archivo.add_command(label="Salir", command=self.on_exit)
        menubar.add_cascade(label="Archivo", menu=m_archivo)

        m_ayuda = tk.Menu(menubar, tearoff=0)
        m_ayuda.add_command(label="Acerca de", command=self.show_about)
        menubar.add_cascade(label="Ayuda", menu=m_ayuda)
        self.config(menu=menubar)

    def _build_main(self):
        # Header
        header = tk.Frame(self)
        header.pack(fill="x", padx=16, pady=(16, 8))
        tk.Label(header, text="CipherMorph", font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Label(header, text="Encriptador Metamórfico Visual", fg="#607d8b").pack(side="left", padx=(10, 0))

        # Main actions
        actions = tk.Frame(self)
        actions.pack(fill="x", padx=16)
        ttk.Button(actions, text="Encriptar", command=self.show_encrypt).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Desencriptar", command=self.show_decrypt).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Salir", command=self.on_exit).pack(side="left")

        sep = ttk.Separator(self)
        sep.pack(fill="x", pady=10)

        # Content frame (swappable)
        self.content = tk.Frame(self)
        self.content.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        # Default view: help
        self.show_welcome()

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def show_welcome(self):
        self.clear_content()
        info = tk.Label(self.content, anchor="w", justify="left", font=("Segoe UI", 10))
        info.pack(fill="both", expand=True)
        info.config(text=(
            "Bienvenido a CipherMorph.\n\n"
            "- Admite textos de 1 a 10 caracteres.\n"
            "- Caracteres válidos: a-z, A-Z, 0-9 (sin espacios).\n"
            "- Métodos disponibles: A) Híbrido Caótico-Visual, B) Afin-Helicoidal.\n"
            "- Puede usar semilla temporal para resultados no repetibles.\n"
            "- Active el modo educativo para ver el proceso paso a paso."
        ))

    def _build_common_controls(self, frame: tk.Frame):
        # Method selection and seed controls shared by Encrypt/Decrypt
        ctrl = tk.Frame(frame)
        ctrl.pack(fill="x", pady=(0, 6))
        tk.Label(ctrl, text="Método:").grid(row=0, column=0, sticky="w")
        method = ttk.Combobox(ctrl, values=["A - Híbrido Caótico-Visual", "B - Afin-Helicoidal"], state="readonly", width=32)
        method.current(0)
        method.grid(row=0, column=1, sticky="w", padx=(6, 0))

        use_time = tk.BooleanVar(value=True)
        edu_mode = tk.BooleanVar(value=False)
        tk.Label(ctrl, text="Semilla manual (opcional):").grid(row=1, column=0, sticky="w", pady=(6, 0))
        seed_entry = ttk.Entry(ctrl, width=18)
        seed_entry.grid(row=1, column=1, sticky="w", padx=(6, 0), pady=(6, 0))
        ttk.Checkbutton(ctrl, text="Usar semilla temporal", variable=use_time).grid(row=1, column=2, sticky="w", padx=(10, 0), pady=(6, 0))
        ttk.Checkbutton(ctrl, text="Modo educativo", variable=edu_mode).grid(row=1, column=3, sticky="w", padx=(10, 0), pady=(6, 0))

        return method, seed_entry, use_time, edu_mode

    def show_encrypt(self):
        self.clear_content()
        frame = tk.Frame(self.content)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Texto a encriptar (1-10 caracteres)").pack(anchor="w")
        entry = ttk.Entry(frame, width=46)
        entry.pack(anchor="w", pady=(2, 8))
        # Simple validation: allow only base62 characters
        vcmd = (self.register(lambda s: all(c in ALPHABET for c in s)), "%P")
        entry.configure(validate="key", validatecommand=vcmd)

        method, seed_entry, use_time, edu_mode = self._build_common_controls(frame)

        out_label = tk.Label(frame, text="Resultado (cifrado)")
        out_label.pack(anchor="w", pady=(10, 0))
        out = tk.Text(frame, height=4, wrap="word")
        out.pack(fill="x")

        btns = tk.Frame(frame)
        btns.pack(fill="x", pady=8)
        def do_encrypt():
            text = entry.get().strip()
            if not text:
                messagebox.showwarning("Validación", "Ingrese un texto (1 a 10 caracteres)")
                return
            try:
                manual_seed = int(seed_entry.get()) if seed_entry.get().strip() else None
            except ValueError:
                messagebox.showerror("Semilla inválida", "La semilla debe ser numérica.")
                return
            seed = normalize_seed(manual_seed, use_time.get())
            method_code = "A" if method.current() == 0 else "B"
            try:
                ct, steps = encrypt(text, seed, method_code)
            except Exception as e:
                messagebox.showerror("Error de encriptación", str(e))
                return
            out.delete("1.0", tk.END)
            out.insert(tk.END, ct)
            if edu_mode.get():
                EducationalWindow(self, "Encriptación", steps, seed, method_code)
        ttk.Button(btns, text="Encriptar", command=do_encrypt).pack(side="left")
        ttk.Button(btns, text="Copiar", command=lambda: self.clipboard_append(out.get("1.0", "end").strip())).pack(side="left", padx=6)

    def show_decrypt(self):
        self.clear_content()
        frame = tk.Frame(self.content)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Texto cifrado").pack(anchor="w")
        entry = ttk.Entry(frame, width=64)
        entry.pack(anchor="w", pady=(2, 8))
        vcmd = (self.register(lambda s: all(c in ALPHABET for c in s)), "%P")
        entry.configure(validate="key", validatecommand=vcmd)

        method, seed_entry, use_time, edu_mode = self._build_common_controls(frame)
        # For decryption the seed inputs are ignored (embedded in header), but we keep UI consistent
        for widget in (seed_entry,):
            widget.configure(state="disabled")
        for_chk = [w for w in frame.winfo_children() if isinstance(w, ttk.Checkbutton)]

        out_label = tk.Label(frame, text="Resultado (texto original)")
        out_label.pack(anchor="w", pady=(10, 0))
        out = tk.Text(frame, height=4, wrap="word")
        out.pack(fill="x")

        btns = tk.Frame(frame)
        btns.pack(fill="x", pady=8)
        def do_decrypt():
            text = entry.get().strip()
            if not text:
                messagebox.showwarning("Validación", "Ingrese el texto cifrado")
                return
            hint = "A" if method.current() == 0 else "B"
            try:
                pt, steps = decrypt(text, hint)
            except Exception as e:
                messagebox.showerror("Error de desencriptación", str(e))
                return
            out.delete("1.0", tk.END)
            out.insert(tk.END, pt)
            # Extract seed from header for display
            if edu_mode.get():
                seed = 0
                if text.startswith("A"):
                    from .utils import base62_decode_int
                    seed = base62_decode_int(text[1:9])
                    code = "A"
                elif text.startswith("B"):
                    from .utils import base62_decode_int
                    seed = base62_decode_int(text[1:7])
                    code = "B"
                else:
                    code = "?"
                EducationalWindow(self, "Desencriptación", steps, seed, code)
        ttk.Button(btns, text="Desencriptar", command=do_decrypt).pack(side="left")
        ttk.Button(btns, text="Copiar", command=lambda: self.clipboard_append(out.get("1.0", "end").strip())).pack(side="left", padx=6)

    def on_exit(self):
        self.destroy()

    def show_about(self):
        messagebox.showinfo(
            "Acerca de",
            "CipherMorph — Encriptador Metamórfico Visual\n\n"
            "- Dos métodos: A) Híbrido Caótico-Visual, B) Afin-Helicoidal.\n"
            "- Admite semilla temporal para resultados distintos.\n"
            "- Compatible con Windows (.exe vía PyInstaller).",
        )


class EducationalWindow(tk.Toplevel):
    def __init__(self, master, title: str, steps: list[dict], seed: int, method_code: str):
        super().__init__(master)
        self.title(f"{title} — Modo Educativo")
        self.geometry("760x420")
        center_window(self)
        tk.Label(self, text=f"Método {method_code} | Semilla: {seed} ({timestamp_human(seed)})", fg="#455a64").pack(anchor="w", padx=10, pady=(8, 4))
        cols = list(sorted({k for d in steps for k in d.keys()}))
        tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=80, stretch=True)
        tree.pack(fill="both", expand=True, padx=10, pady=8)
        # Stream rows to simulate real-time visualization
        def stream_rows():
            for st in steps:
                vals = [st.get(c, "") for c in cols]
                tree.insert("", "end", values=vals)
                self.update_idletasks()
                time.sleep(0.03)
        threading.Thread(target=stream_rows, daemon=True).start()


def main():
    root = CipherMorphApp()
    Splash(root)
    root.mainloop()


if __name__ == "__main__":
    main()

