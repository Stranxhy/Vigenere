import tkinter as tk
from tkinter import ttk, messagebox

from cryptanalysis import estimate_key_lengths, crack_key, index_of_coincidence
from cipher import vigenere_decrypt, _alpha
from ui.widgets import make_text, make_entry, make_button, make_label, set_readonly
from constants import C_BG, C_PANEL, C_ACCENT, C_GREEN, C_DIM, C_TEXT, FREQ_TABLES, IC_REF


class AnalysisTab(tk.Frame):
    """
    Pestaña 2 — Criptoanálisis.
    Rompe el cifrado sin conocer la clave usando:
      1. Test de Kasiski  → estima la longitud de clave
      2. Índice de Coincidencia (IC) → confirma la longitud
      3. Análisis de frecuencias → descubre cada letra de la clave
    """

    def __init__(self, parent, on_use_key, **kw):
        super().__init__(parent, bg=C_BG, **kw)
        self.on_use_key = on_use_key  # callback → app.py
        self._build()

    def load_text(self, text: str):
        """Recibe el texto cifrado desde la pestaña Cifrar/Descifrar."""
        self.analysis_inp.delete("1.0", "end")
        self.analysis_inp.insert("1.0", text)

    # ── construcción de la UI ─────────────────────────────────────────────────

    def _build(self):
        self.columnconfigure(0, weight=2, minsize=320)
        self.columnconfigure(1, weight=3)
        self.rowconfigure(0, weight=1)
        self._build_left_panel()
        self._build_right_panel()

    def _build_left_panel(self):
        """Panel izquierdo: entrada del texto cifrado y controles de análisis."""
        left = tk.Frame(self, bg=C_BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(12, 6), pady=10)
        left.columnconfigure(0, weight=1)
        left.rowconfigure(1, weight=1)

        make_label(left, "Texto cifrado (clave desconocida)", dim=True).grid(
            row=0, sticky="w", pady=(0, 4))

        self.analysis_inp = make_text(left)
        self.analysis_inp.grid(row=1, sticky="nsew")

        self._build_language_controls(left)

        self.ic_lbl = make_label(left, "", dim=True)
        self.ic_lbl.grid(row=3, sticky="w", pady=4)

    def _build_language_controls(self, parent):
        """Selector de idioma + botones Analizar y Limpiar."""
        row = tk.Frame(parent, bg=C_BG)
        row.grid(row=2, sticky="ew", pady=8)

        make_label(row, "Idioma:", dim=True, bg=C_BG).pack(side="left")
        self.lang_var = tk.StringVar(value="Español")
        ttk.Combobox(
            row, textvariable=self.lang_var,
            values=["Español", "Inglés"],
            state="readonly", width=9, font=("Consolas", 10),
        ).pack(side="left", padx=(4, 12))

        make_button(row, "🔍  Analizar", self._analyze, accent=True).pack(side="left")
        make_button(row, "✕", self._clear).pack(side="left", padx=6)

    def _build_right_panel(self):
        """Panel derecho: tabla de candidatos, crack y resultado descifrado."""
        right = tk.Frame(self, bg=C_BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 12), pady=10)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(5, weight=1)

        self._build_candidates_table(right)
        self._build_crack_controls(right)
        self._build_key_display(right)
        self._build_decrypted_output(right)

        self.status = tk.Label(right, text="", bg=C_BG, fg=C_DIM,
                               font=("Consolas", 8), anchor="w",
                               wraplength=460, justify="left")
        self.status.grid(row=6, sticky="ew", pady=(4, 0))

    def _build_candidates_table(self, parent):
        make_label(parent, "Longitudes de clave candidatas", dim=True).grid(
            row=0, sticky="w", pady=(0, 4))

        cols = ("Longitud", "IC Promedio", "Score Kasiski", "Probabilidad")
        self.tree = ttk.Treeview(parent, columns=cols, show="headings",
                                 height=7, selectmode="browse")
        for col, w in zip(cols, (70, 100, 220, 90)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center", stretch=False)
        self.tree.grid(row=1, sticky="ew")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def _build_crack_controls(self, parent):
        row = tk.Frame(parent, bg=C_BG)
        row.grid(row=2, sticky="ew", pady=8)

        make_label(row, "Longitud de clave:", dim=True, bg=C_BG).pack(side="left")
        self.klen_var = tk.StringVar()
        make_entry(row, textvariable=self.klen_var, width=5).pack(side="left", padx=6)
        make_button(row, "🗝  Descifrar sin clave", self._crack, accent=True).pack(
            side="left", padx=4)

    def _build_key_display(self, parent):
        frame = tk.Frame(parent, bg=C_PANEL, padx=10, pady=6)
        frame.grid(row=3, sticky="ew", pady=(0, 6))

        make_label(frame, "Clave descubierta:", dim=True, bg=C_PANEL).pack(side="left")
        self.found_key = tk.StringVar(value="—")
        tk.Label(frame, textvariable=self.found_key,
                 bg=C_PANEL, fg=C_ACCENT,
                 font=("Consolas", 15, "bold")).pack(side="left", padx=10)
        make_button(frame, "Usar clave →", self._use_key).pack(side="right")

    def _build_decrypted_output(self, parent):
        hdr = tk.Frame(parent, bg=C_BG)
        hdr.grid(row=4, sticky="ew", pady=(4, 2))
        make_label(hdr, "Texto descifrado", dim=True, bg=C_BG).pack(side="left")
        make_button(hdr, "Copiar", self._copy_cracked).pack(side="right")

        self.cracked_txt = make_text(parent, height=8)
        self.cracked_txt.grid(row=5, sticky="nsew")
        self.cracked_txt.config(state="disabled")

    # ── acciones ──────────────────────────────────────────────────────────────

    def _analyze(self):
        ct    = self.analysis_inp.get("1.0", "end-1c").strip()
        clean = _alpha(ct)

        if not ct:
            messagebox.showwarning("Atención", "Ingresa el texto cifrado a analizar.")
            return
        if len(clean) < 40:
            messagebox.showwarning("Texto muy corto",
                f"Se necesitan al menos 40 letras.\n"
                f"Texto actual: {len(clean)} letras.\n\n"
                f"Cifra un párrafo completo en la pestaña anterior.")
            return

        lang   = self.lang_var.get()
        ic_nat = IC_REF[lang]

        for row in self.tree.get_children():
            self.tree.delete(row)

        candidates = estimate_key_lengths(ct)
        for i, c in enumerate(candidates):
            lpg         = len(clean) // c["length"]
            reliability = "✓ bueno" if lpg >= 20 else "~ regular" if lpg >= 10 else "✗ poco"
            tag         = "best" if i == 0 else ("good" if i < 3 else "")
            self.tree.insert("", "end",
                values=(c["length"], f"{c['ic']:.4f}",
                        f"{c['kasiski']}  ({lpg} letras/grupo  {reliability})",
                        f"{min(c['score']*100, 99.9):.1f}%"),
                tags=(tag,))

        self.tree.tag_configure("best", foreground=C_GREEN)
        self.tree.tag_configure("good", foreground=C_TEXT)

        first = self.tree.get_children()
        if first:
            self.tree.selection_set(first[0])
            self.klen_var.set(str(candidates[0]["length"]))

        ic_global = index_of_coincidence(ct)
        self.ic_lbl.config(
            text=f"IC global: {ic_global:.4f}  ({lang} ≈ {ic_nat} | aleatorio ≈ 0.038)"
                 f"  |  {len(clean)} letras")
        self.status.config(fg=C_DIM,
            text="Selecciona una longitud de clave y pulsa 'Descifrar sin clave'.")

    def _on_select(self, _=None):
        sel = self.tree.selection()
        if sel:
            vals = self.tree.item(sel[0])["values"]
            if vals:
                self.klen_var.set(str(vals[0]))

    def _crack(self):
        ct = self.analysis_inp.get("1.0", "end-1c").strip()
        if not ct:
            messagebox.showwarning("Atención", "Ingresa el texto cifrado.")
            return
        try:
            klen = int(self.klen_var.get())
            if klen < 1:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Atención", "Ingresa una longitud de clave válida.")
            return

        freq_table = FREQ_TABLES[self.lang_var.get()]
        key        = crack_key(ct, klen, freq_table)
        decrypted  = vigenere_decrypt(ct, key)

        self.found_key.set(key)
        set_readonly(self.cracked_txt, decrypted)
        self.status.config(fg=C_GREEN,
            text=f"✓ Clave descubierta: {key}  |  Longitud: {klen}  |  "
                 f"Si el resultado no es legible, prueba otra longitud.")

    def _use_key(self):
        key = self.found_key.get()
        if key == "—":
            messagebox.showinfo("Info", "Primero ejecuta el criptoanálisis.")
            return
        self.on_use_key(key)  # app.py carga la clave en la pestaña Cifrar/Descifrar

    def _clear(self):
        self.analysis_inp.delete("1.0", "end")
        for row in self.tree.get_children():
            self.tree.delete(row)
        set_readonly(self.cracked_txt, "")
        self.found_key.set("—")
        self.ic_lbl.config(text="")
        self.status.config(text="")

    def _copy_cracked(self):
        text = self.cracked_txt.get("1.0", "end-1c")
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.status.config(fg=C_DIM, text="✓ Copiado al portapapeles")
