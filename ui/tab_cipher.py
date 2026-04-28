import tkinter as tk
from tkinter import messagebox

from cipher import vigenere_encrypt, vigenere_decrypt, _alpha
from ui.widgets import make_text, make_entry, make_button, make_label, set_readonly
from constants import C_BG, C_GREEN, C_DIM


class CipherTab(tk.Frame):
    """
    Pestaña 1 — Cifrar / Descifrar.
    El usuario ingresa texto y clave; puede cifrar o descifrar manualmente.
    """

    def __init__(self, parent, on_send_to_analysis, **kw):
        super().__init__(parent, bg=C_BG, **kw)
        self.on_send_to_analysis = on_send_to_analysis  # callback → app.py
        self._build()

    def set_key(self, key: str):
        """Permite que app.py cargue la clave descubierta en el criptoanálisis."""
        self.key_var.set(key)

    # ── construcción de la UI ─────────────────────────────────────────────────

    def _build(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(4, weight=1)

        make_label(self, "Texto de entrada", dim=True).grid(
            row=0, column=0, sticky="w", padx=14, pady=(10, 2))

        self.inp_txt = make_text(self, height=9)
        self.inp_txt.grid(row=1, column=0, sticky="nsew", padx=14)

        self._build_controls()

        res_hdr = tk.Frame(self, bg=C_BG)
        res_hdr.grid(row=3, column=0, sticky="ew", padx=14, pady=(4, 2))
        make_label(res_hdr, "Resultado", dim=True, bg=C_BG).pack(side="left")
        make_button(res_hdr, "Copiar", self._copy).pack(side="right")
        make_button(res_hdr, "→ Usar en Criptoanálisis", self._send).pack(side="right", padx=6)

        self.out_txt = make_text(self, height=9)
        self.out_txt.grid(row=4, column=0, sticky="nsew", padx=14)
        self.out_txt.config(state="disabled")

        self.status = tk.Label(self, text="", bg=C_BG, fg=C_GREEN,
                               font=("Consolas", 9), anchor="w")
        self.status.grid(row=5, column=0, sticky="ew", padx=14, pady=(4, 6))

    def _build_controls(self):
        ctrl = tk.Frame(self, bg=C_BG)
        ctrl.grid(row=2, column=0, sticky="ew", padx=14, pady=8)

        make_label(ctrl, "Clave:", dim=True, bg=C_BG).pack(side="left")
        self.key_var = tk.StringVar(value="CLAVE")
        make_entry(ctrl, textvariable=self.key_var, width=22).pack(side="left", padx=(6, 18))

        make_button(ctrl, "🔒  Cifrar",    self._encrypt, accent=True).pack(side="left", padx=3)
        make_button(ctrl, "🔓  Descifrar", self._decrypt).pack(side="left", padx=3)
        make_button(ctrl, "✕  Limpiar",   self._clear).pack(side="left", padx=3)

    # ── acciones ──────────────────────────────────────────────────────────────

    def _encrypt(self):
        try:
            pt  = self.inp_txt.get("1.0", "end-1c")
            key = self.key_var.get().strip()
            if not pt.strip():
                messagebox.showwarning("Atención", "Ingresa el texto a cifrar.")
                return
            ct = vigenere_encrypt(pt, key)
            set_readonly(self.out_txt, ct)
            self.status.config(fg=C_GREEN,
                text=f"✓ Cifrado exitoso  |  Clave: {_alpha(key)}  |  {len(_alpha(ct))} letras cifradas")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _decrypt(self):
        try:
            ct  = self.inp_txt.get("1.0", "end-1c")
            key = self.key_var.get().strip()
            if not ct.strip():
                messagebox.showwarning("Atención", "Ingresa el texto a descifrar.")
                return
            pt = vigenere_decrypt(ct, key)
            set_readonly(self.out_txt, pt)
            self.status.config(fg=C_GREEN,
                text=f"✓ Descifrado exitoso  |  Clave: {_alpha(key)}")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _clear(self):
        self.inp_txt.delete("1.0", "end")
        set_readonly(self.out_txt, "")
        self.status.config(text="")

    def _copy(self):
        text = self.out_txt.get("1.0", "end-1c")
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.status.config(fg=C_DIM, text="✓ Copiado al portapapeles")

    def _send(self):
        text = self.out_txt.get("1.0", "end-1c").strip()
        if not text:
            messagebox.showinfo("Info", "No hay resultado aún. Cifra un texto primero.")
            return
        self.on_send_to_analysis(text)  # app.py mueve el texto y cambia de pestaña
