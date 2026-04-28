import tkinter as tk
from tkinter import ttk, messagebox

from ui.tab_cipher import CipherTab
from ui.tab_analysis import AnalysisTab
from constants import C_BG, C_PANEL, C_CARD, C_ACCENT, C_TEXT, C_DIM


class VigenereApp(tk.Tk):
    """
    Ventana principal de la aplicación.
    Crea el notebook con las dos pestañas y gestiona la comunicación entre ellas.
    """

    def __init__(self):
        super().__init__()
        self.title("Vigenère · Cifrado y Criptoanálisis")
        self.geometry("980x680")
        self.minsize(800, 560)
        self.configure(bg=C_BG)
        self._setup_styles()
        self._build_ui()

    # ── estilos globales de ttk ───────────────────────────────────────────────

    def _setup_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure("TNotebook", background=C_BG, borderwidth=0)
        s.configure("TNotebook.Tab", background=C_PANEL, foreground=C_DIM,
                    padding=[18, 8], font=("Consolas", 10))
        s.map("TNotebook.Tab",
              background=[("selected", C_CARD)],
              foreground=[("selected", C_TEXT)])

        s.configure("Treeview", background=C_PANEL, foreground=C_TEXT,
                    fieldbackground=C_PANEL, rowheight=24, font=("Consolas", 10))
        s.configure("Treeview.Heading", background=C_CARD, foreground=C_ACCENT,
                    font=("Consolas", 10, "bold"))
        s.map("Treeview",
              background=[("selected", C_ACCENT)],
              foreground=[("selected", "#ffffff")])

        s.configure("Vertical.TScrollbar",
                    background=C_CARD, troughcolor=C_PANEL, arrowcolor=C_DIM)

    # ── construcción de la ventana ────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=8)

        # Las pestañas se comunican a través de callbacks definidos aquí
        self.analysis_tab = AnalysisTab(self.nb, on_use_key=self._on_use_key)
        self.cipher_tab   = CipherTab(self.nb, on_send_to_analysis=self._on_send_to_analysis)

        self.nb.add(self.cipher_tab,   text="   Cifrar / Descifrar   ")
        self.nb.add(self.analysis_tab, text="   Criptoanálisis   ")

    def _build_header(self):
        hdr = tk.Frame(self, bg=C_BG, pady=8)
        hdr.pack(fill="x", padx=20)
        tk.Label(hdr, text="Vigenère", bg=C_BG, fg=C_ACCENT,
                 font=("Consolas", 18, "bold")).pack(side="left")
        tk.Label(hdr, text="  Cifrado y Criptoanálisis — Seguridad de Datos",
                 bg=C_BG, fg=C_DIM, font=("Consolas", 9)).pack(side="left", pady=(10, 0))
        tk.Frame(self, bg=C_ACCENT, height=2).pack(fill="x", padx=20)

    # ── comunicación entre pestañas ───────────────────────────────────────────

    def _on_send_to_analysis(self, text: str):
        """CipherTab llama esto al presionar '→ Usar en Criptoanálisis'."""
        self.analysis_tab.load_text(text)
        self.nb.select(1)

    def _on_use_key(self, key: str):
        """AnalysisTab llama esto al presionar 'Usar clave →'."""
        self.cipher_tab.set_key(key)
        messagebox.showinfo("Listo", f"Clave '{key}' cargada en la pestaña Cifrar/Descifrar.")
        self.nb.select(0)
