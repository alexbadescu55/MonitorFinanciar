"""Aspectul interfeței: culorile, fonturile și stilurile elementelor ttk."""

from tkinter import font as tkfont
from tkinter import ttk

# Culorile interfeței
FUNDAL = "#f4f6f9"
PANOU = "#ffffff"
TEXT = "#1f2933"
TEXT_SECUNDAR = "#5b6776"
BORDURA = "#d0d7de"
EVIDENTIERE = "#e9edf2"
ACCENT = "#1d5fbf"
ACCENT_INCHIS = "#174ea6"
CRESTERE = "#1a7f37"
SCADERE = "#c62828"

# Fonturile interfeței (aceeași familie ca textul din grafice)
FAMILIE_FONT = "DejaVu Sans"
FONT_TITLU = (FAMILIE_FONT, 16, "bold")
FONT_ALDIN = (FAMILIE_FONT, 10, "bold")
FONT_MIC = (FAMILIE_FONT, 9)


def latime_text(numar_caractere):
    """Întoarce lățimea în pixeli a unui text cu numărul dat de caractere."""
    return numar_caractere * tkfont.nametofont("TkDefaultFont").measure("0")


def configureaza_stilul(fereastra):
    """Stabilește tema, fonturile și culorile elementelor din fereastră."""
    for nume in ["TkDefaultFont", "TkTextFont", "TkHeadingFont"]:
        tkfont.nametofont(nume).configure(family=FAMILIE_FONT, size=10)
    inaltime_text = tkfont.nametofont("TkDefaultFont").metrics("linespace")

    fereastra.configure(background=FUNDAL)
    stil = ttk.Style(fereastra)
    stil.theme_use("clam")
    # Culorile de bază, valabile pentru toate elementele
    stil.configure(
        ".", background=FUNDAL, foreground=TEXT, bordercolor=BORDURA,
        lightcolor=FUNDAL, darkcolor=FUNDAL,
    )
    stil.map(".", background=[("active", FUNDAL)])

    # Etichetele
    stil.configure("Titlu.TLabel", font=FONT_TITLU)
    stil.configure("Secundar.TLabel", font=FONT_MIC, foreground=TEXT_SECUNDAR)
    stil.configure("Valoare.TLabel", font=FONT_ALDIN)
    stil.configure("TLabelframe", relief="solid", borderwidth=1)
    stil.configure("TLabelframe.Label", font=FONT_ALDIN, foreground=TEXT_SECUNDAR)

    # Butoanele: cele obișnuite și butonul evidențiat
    stil.configure("TButton", padding=(12, 5))
    stil.map("TButton", background=[("pressed", BORDURA), ("active", EVIDENTIERE)])
    stil.configure("Accent.TButton", background=ACCENT, foreground="white")
    stil.map("Accent.TButton", background=[("pressed", ACCENT_INCHIS), ("active", ACCENT_INCHIS)])

    # Listele derulante rămân albe și atunci când sunt selectate
    stil.configure("TCombobox", padding=4)
    stil.map(
        "TCombobox",
        fieldbackground=[("readonly", PANOU)],
        selectbackground=[("readonly", PANOU)],
        selectforeground=[("readonly", TEXT)],
        background=[("active", PANOU)],
    )

    # Taburile și tabelele
    stil.configure("TNotebook.Tab", padding=(14, 7))
    stil.map(
        "TNotebook.Tab",
        background=[("selected", PANOU), ("!selected", FUNDAL)],
        lightcolor=[("selected", PANOU), ("!selected", FUNDAL)],
    )
    stil.configure(
        "Treeview", rowheight=inaltime_text + 10, background=PANOU, fieldbackground=PANOU
    )
    stil.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "white")])
    stil.configure("Treeview.Heading", font=FONT_ALDIN, relief="flat", padding=(6, 5))
    stil.map("Treeview.Heading", background=[("active", EVIDENTIERE)])

    # Bara de progres
    stil.configure("TProgressbar", background=ACCENT, troughcolor=BORDURA)
