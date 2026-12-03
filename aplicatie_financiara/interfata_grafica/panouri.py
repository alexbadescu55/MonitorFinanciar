"""Părțile interfeței care afișează date: tabelul de cotații, indicatorii și predicțiile."""

from tkinter import ttk

from aplicatie_financiara import configurare
from aplicatie_financiara.interfata_grafica import stil
from aplicatie_financiara.interfata_grafica.formatare import (
    text_data,
    text_ecuatie,
    text_pret,
    text_procent,
    text_variatie,
    text_zile,
)

# Indicatorii afișați: cheia din rezultatul analizei, denumirea și felul valorii
INDICATORI = [
    ("ultima_valoare", "Ultima valoare", "pret"),
    ("variatie_perioada", "Variație în perioadă", "variatie"),
    ("minim", "Minim", "pret"),
    ("maxim", "Maxim", "pret"),
    ("medie", "Medie", "pret"),
    ("randament_mediu", "Randament zilnic", "variatie"),
    ("volatilitate_zilnica", "Volatilitate zilnică", "procent"),
    ("volatilitate_anuala", "Volatilitate anuală", "procent"),
    ("medie_scurta", f"Medie pe {text_zile(configurare.FEREASTRA_SCURTA)}", "pret"),
    ("medie_lunga", f"Medie pe {text_zile(configurare.FEREASTRA_LUNGA)}", "pret"),
    ("tendinta", "Tendința mediilor", "text"),
    ("pret_in_lei", "Echivalent în lei", "pret"),
]

# Metodele de predicție: cheia din rezultatul predictorului și denumirea afișată
METODE = [
    ("trend_recent", "Trend recent amortizat (NumPy)"),
    ("trend_liniar", "Trend liniar (SymPy)"),
    ("simulare_median", "Simulare, scenariu median (SimPy)"),
]

# Textele afișate sub tabelul de predicții
MESAJ_FARA_PREDICTII = (
    "Apăsați „Generează predicții” pentru a estima evoluția din zilele următoare."
)
MESAJ_AVERTISMENT = (
    "Predicțiile sunt estimări matematice orientative, nu recomandări de investiții."
)


class TabelCotatii(ttk.Frame):
    """Tabelul cu cotațiile unei categorii și rezumatul pieței, afișat sub el."""

    def __init__(self, parinte, categorie, la_selectie):
        super().__init__(parinte, padding=(0, 0, 0, 8))
        self.categorie = categorie
        # Funcția apelată atunci când utilizatorul alege un rând din tabel
        self.la_selectie = la_selectie

        self.tabel = ttk.Treeview(
            self, columns=("simbol", "denumire", "pret", "variatie"),
            show="headings", height=9, selectmode="browse",
        )
        self.tabel.column("simbol", width=stil.latime_text(8), anchor="w")
        self.tabel.column("denumire", width=stil.latime_text(18), anchor="w")
        self.tabel.column("pret", width=stil.latime_text(12), anchor="e")
        self.tabel.column("variatie", width=stil.latime_text(12), anchor="e")
        self.tabel.heading("simbol", text="Simbol", anchor="w")
        self.tabel.heading("denumire", text="Denumire", anchor="w")
        self.tabel.heading("pret", text=configurare.UNITATI[categorie], anchor="e")
        self.tabel.heading("variatie", text="Variație", anchor="e")
        self.tabel.tag_configure("crestere", foreground=stil.CRESTERE)
        self.tabel.tag_configure("scadere", foreground=stil.SCADERE)

        # Rândurile sunt create o singură dată, cu simbolul ca identificator (iid);
        # ulterior li se schimbă doar valorile
        for simbol in configurare.ELEMENTE[categorie]:
            denumire = configurare.ELEMENTE[categorie][simbol]
            self.tabel.insert("", "end", iid=simbol, values=[simbol, denumire, "–", "–"])
        # Metodele legate cu bind primesc de la Tkinter evenimentul, chiar dacă nu îl folosesc
        self.tabel.bind("<<TreeviewSelect>>", self._la_selectarea_unui_rand)
        self.tabel.pack(fill="x")

        self.eticheta_rezumat = ttk.Label(self, style="Secundar.TLabel", justify="left")
        self.eticheta_rezumat.pack(fill="x", padx=8, pady=(8, 0))
        self.afiseaza_mesaj("Se descarcă cotațiile…")

    def afiseaza(self, cotatii, rezumat, sursa):
        """Scrie în tabel prețurile și variațiile primite, apoi rezumatul pieței."""
        for cotatie in cotatii:
            simbol = cotatie["simbol"]
            variatie = cotatie["variatie"]
            if variatie > 0:
                variatie_afisata = "▲ " + text_variatie(variatie)
                sens = "crestere"
            elif variatie < 0:
                variatie_afisata = "▼ " + text_variatie(variatie)
                sens = "scadere"
            else:
                variatie_afisata = text_variatie(variatie)
                sens = "neschimbat"
            valori = [simbol, cotatie["denumire"], text_pret(cotatie["pret"]), variatie_afisata]
            self.tabel.item(simbol, values=valori, tags=[sens])

        text = (
            f"▲ {rezumat['in_crestere']} în creștere · ▼ {rezumat['in_scadere']} în scădere"
            f" · variație medie {text_variatie(rezumat['variatie_medie'])}\n"
            f"Cea mai bună evoluție: {rezumat['cel_mai_bun']} · "
            f"cea mai slabă: {rezumat['cel_mai_slab']}\n{sursa}"
        )
        self.eticheta_rezumat.configure(text=text)

    def afiseaza_mesaj(self, mesaj):
        """Afișează sub tabel un mesaj, în locul rezumatului pieței."""
        # Cele două rânduri goale păstrează înălțimea de trei rânduri a textului
        self.eticheta_rezumat.configure(text=f"{mesaj}\n\n")

    def simbol_selectat(self):
        """Întoarce simbolul rândului selectat sau None, dacă nu este selectat niciunul."""
        selectie = self.tabel.selection()
        if len(selectie) == 0:
            return None
        return selectie[0]

    def selecteaza_primul(self):
        """Selectează primul rând din tabel."""
        self.tabel.selection_set(self.tabel.get_children()[0])

    def deselecteaza(self):
        """Anulează selecția din tabel."""
        self.tabel.selection_remove(self.tabel.selection())

    def _la_selectarea_unui_rand(self, eveniment):
        """Anunță fereastra principală că utilizatorul a ales un element."""
        simbol = self.simbol_selectat()
        if simbol is not None:
            self.la_selectie(self.categorie, simbol)


class PanouIndicatori(ttk.LabelFrame):
    """Panoul cu indicatorii financiari ai perioadei analizate."""

    def __init__(self, parinte):
        super().__init__(parinte, text="Indicatori", padding=(12, 6))
        self.columnconfigure(1, weight=1)
        self.columnconfigure(3, weight=1)
        self.etichete = {}
        for pozitie in range(len(INDICATORI)):
            cheie, denumire, fel = INDICATORI[pozitie]
            # Indicatorii sunt așezați câte doi pe fiecare rând
            rand = pozitie // 2
            coloana = (pozitie % 2) * 2
            eticheta_denumire = ttk.Label(self, text=denumire, style="Secundar.TLabel")
            eticheta_denumire.grid(row=rand, column=coloana, sticky="w", pady=3)
            eticheta = ttk.Label(self, text="–", style="Valoare.TLabel")
            eticheta.grid(row=rand, column=coloana + 1, sticky="e", padx=(6, 14), pady=3)
            self.etichete[cheie] = eticheta

    def afiseaza(self, indicatori, prima_zi, ultima_zi):
        """Afișează valorile indicatorilor și intervalul de timp la care se referă."""
        self.configure(text=f"Indicatori · {text_data(prima_zi)} – {text_data(ultima_zi)}")
        for cheie, denumire, fel in INDICATORI:
            valoare = indicatori[cheie]
            if fel == "pret":
                text = text_pret(valoare)
            elif fel == "variatie":
                text = text_variatie(valoare)
            elif fel == "procent":
                text = text_procent(valoare)
            else:
                text = valoare
            self.etichete[cheie].configure(text=text)

    def goleste(self):
        """Șterge valorile afișate."""
        self.configure(text="Indicatori")
        for cheie in self.etichete:
            self.etichete[cheie].configure(text="–")


class PanouPredictii(ttk.LabelFrame):
    """Panoul cu rezultatele celor trei metode de predicție."""

    def __init__(self, parinte):
        super().__init__(parinte, text="Predicții", padding=(12, 6))
        self.tabel = ttk.Treeview(
            self, columns=("metoda", "pret", "variatie", "interval"),
            show="headings", height=3, selectmode="none",
        )
        self.tabel.column("metoda", width=stil.latime_text(29), anchor="w")
        self.tabel.column("pret", width=stil.latime_text(12), anchor="e")
        self.tabel.column("variatie", width=stil.latime_text(9), anchor="e")
        self.tabel.column("interval", width=stil.latime_text(25), anchor="e")
        self.tabel.heading("metoda", text="Metodă", anchor="w")
        self.tabel.heading("pret", text="Preț estimat", anchor="e")
        self.tabel.heading("variatie", text="Variație", anchor="e")
        self.tabel.heading("interval", text="Interval (90% din scenarii)", anchor="e")
        self.tabel.tag_configure("crestere", foreground=stil.CRESTERE)
        self.tabel.tag_configure("scadere", foreground=stil.SCADERE)

        for cheie, denumire in METODE:
            self.tabel.insert("", "end", iid=cheie, values=[denumire, "–", "–", "–"])
        self.tabel.pack(fill="x")

        self.detalii = ttk.Label(self, justify="left", wraplength=stil.latime_text(80))
        self.detalii.pack(fill="x", pady=(8, 2))
        ttk.Label(self, text=MESAJ_AVERTISMENT, style="Secundar.TLabel").pack(fill="x")
        self.goleste()

    def afiseaza(self, predictii, pret_curent, data_tinta, numar_zile):
        """Completează tabelul cu prețurile estimate și descrie rezultatele sub el."""
        titlu = (
            f"Predicții pentru {text_data(data_tinta)} "
            f"(peste {text_zile(numar_zile)} de tranzacționare)"
        )
        self.configure(text=titlu)

        interval = (
            f"{text_pret(predictii['simulare_limita_jos'][-1])} – "
            f"{text_pret(predictii['simulare_limita_sus'][-1])}"
        )
        for cheie, denumire in METODE:
            # Ultima valoare din fiecare listă este prețul estimat la capătul orizontului
            pret = predictii[cheie][-1]
            # Variația este rotunjită cum apare în tabel, ca și culoarea să corespundă numărului
            variatie = round((pret - pret_curent) / pret_curent * 100, 2)
            sens = "neschimbat"
            if variatie > 0:
                sens = "crestere"
            elif variatie < 0:
                sens = "scadere"
            interval_afisat = "–"
            if cheie == "simulare_median":
                interval_afisat = interval
            valori = [denumire, text_pret(pret), text_variatie(variatie), interval_afisat]
            self.tabel.item(cheie, values=valori, tags=[sens])

        ecuatie = text_ecuatie(predictii["ecuatie"])
        variatie_tinta = (predictii["tinta"] - pret_curent) / pret_curent * 100
        zile = predictii["zile_pana_la_tinta"]
        text = (
            f"Ecuația trendului: {ecuatie}; t = numărul de zile de tranzacționare.\n"
            f"Rezolvarea ecuației arată că prețul ajunge la {text_pret(predictii['tinta'])} "
            f"({text_variatie(variatie_tinta)}) în aproximativ {text_zile(zile)}.\n"
            f"Simulare: {predictii['numar_scenarii']} de scenarii cu variații zilnice aleatoare; "
            f"șocuri găsite în perioada analizată: {predictii['numar_socuri']}."
        )
        self.detalii.configure(text=text)

    def afiseaza_mesaj(self, mesaj):
        """Afișează un mesaj sub tabelul de predicții."""
        # Cele două rânduri goale păstrează înălțimea de trei rânduri a textului
        self.detalii.configure(text=f"{mesaj}\n\n")

    def goleste(self):
        """Șterge predicțiile afișate."""
        self.configure(text="Predicții")
        for cheie, denumire in METODE:
            self.tabel.item(cheie, values=[denumire, "–", "–", "–"], tags=[])
        self.afiseaza_mesaj(MESAJ_FARA_PREDICTII)
