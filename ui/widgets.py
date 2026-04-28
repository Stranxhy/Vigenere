"""
Funciones para crear widgets de Tkinter con el estilo visual del proyecto.
Todos los módulos de UI importan desde aquí en lugar de repetir configuraciones.
"""
import tkinter as tk
from constants import C_BG, C_PANEL, C_CARD, C_ACCENT, C_TEXT, C_DIM


def make_text(parent, height=8, **kw) -> tk.Text:
    return tk.Text(
        parent, height=height,
        bg=C_PANEL, fg=C_TEXT,
        insertbackground=C_TEXT,
        selectbackground=C_ACCENT, selectforeground="#ffffff",
        relief="flat", font=("Consolas", 11),
        wrap="word", padx=10, pady=8, **kw,
    )


def make_entry(parent, **kw) -> tk.Entry:
    return tk.Entry(
        parent,
        bg=C_PANEL, fg=C_TEXT,
        insertbackground=C_TEXT,
        selectbackground=C_ACCENT,
        relief="flat", font=("Consolas", 11),
        disabledbackground=C_CARD, disabledforeground=C_DIM,
        **kw,
    )


def make_button(parent, text, cmd, accent=False, **kw) -> tk.Button:
    bg = C_ACCENT if accent else C_CARD
    ab = "#c73652" if accent else "#32325c"
    return tk.Button(
        parent, text=text, command=cmd,
        bg=bg, fg="#ffffff",
        activebackground=ab, activeforeground="#ffffff",
        relief="flat",
        font=("Consolas", 10, "bold" if accent else "normal"),
        padx=14, pady=5, cursor="hand2", **kw,
    )


def make_label(parent, text, accent=False, dim=False, big=False, bg=None, **kw) -> tk.Label:
    bg  = bg or C_BG
    fg  = C_ACCENT if accent else (C_DIM if dim else C_TEXT)
    fnt = ("Consolas", 18, "bold") if big  else \
          ("Consolas", 10, "bold") if accent else \
          ("Consolas", 9)          if dim   else ("Consolas", 10)
    return tk.Label(parent, text=text, bg=bg, fg=fg, font=fnt, **kw)


def set_readonly(widget: tk.Text, text: str):
    """Escribe texto en un widget Text deshabilitando la edición."""
    widget.config(state="normal")
    widget.delete("1.0", "end")
    widget.insert("1.0", text)
    widget.config(state="disabled")
