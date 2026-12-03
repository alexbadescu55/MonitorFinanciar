"""Ferestrele aplicației: fereastra principală și fereastra jurnalului de activitate."""

import math
import os
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from tkinter import filedialog, messagebox, ttk

from aplicatie_financiara import configurare
from aplicatie_financiara.achizitie_date.api_client import ClientApi, EroareDescarcare
from aplicatie_financiara.achizitie_date.stocare import Stocare
from aplicatie_financiara.interfata_grafica import stil
from aplicatie_financiara.interfata_grafica.formatare import text_ecuatie, text_zile
from aplicatie_financiara.interfata_grafica.grafice import PanouGrafic
from aplicatie_financiara.interfata_grafica.panouri import (
    PanouIndicatori,
    PanouPredictii,
    TabelCotatii,
)
from aplicatie_financiara.procesare_predictie.predictor import Predictor
from aplicatie_financiara.procesare_predictie.procesare import ProcesorDate

# Mesajul afișat când predicțiile sau exportul au nevoie de datele elementului ales,
# dar ele lipsesc: fie se descarcă încă, fie nu au putut fi obținute
MESAJ_FARA_DATE = (
    "Datele elementului ales nu sunt afișate. "
    "Mesajul din locul graficului arată de ce."
)


class FereastraJurnal(tk.Toplevel):
    """Fereastră secundară care afișează jurnalul de activitate."""

    def __init__(self, parinte, stocare):
        super().__init__(parinte)
        self.stocare = stocare
        self.title("Jurnal de activitate")
        self.geometry("820x420")
        self.configure(background=stil.FUNDAL)

        butoane = ttk.Frame(self, padding=12)
        butoane.pack(side="bottom", fill="x")
        ttk.Button(butoane, text="Închide", command=self.destroy).pack(side="right")
        ttk.Button(butoane, text="Reîncarcă", command=self.reincarca).pack(side="right", padx=8)

        cadru = ttk.Frame(self, padding=(12, 12, 12, 0))
        cadru.pack(fill="both", expand=True)
        bara_derulare = ttk.Scrollbar(cadru, orient="vertical")
        self.text = tk.Text(
            cadru, wrap="word", font="TkFixedFont", background=stil.PANOU, foreground=stil.TEXT,
            borderwidth=0, highlightthickness=0, padx=10, pady=8,
        )
        self.text.configure(yscrollcommand=bara_derulare.set)
        bara_derulare.configure(command=self.text.yview)
        bara_derulare.pack(side="right", fill="y")
        self.text.pack(fill="both", expand=True)
        self.reincarca()

    def reincarca(self):
        """Citește jurnalul din fișier și îl afișează; liniile noi sunt la sfârșit."""
        linii = self.stocare.citeste_jurnal()
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        if len(linii) == 0:
            self.text.insert("end", "Jurnalul este gol.")
        for linie in linii:
            self.text.insert("end", linie)
        # Textul este doar afișat, nu poate fi modificat de utilizator
        self.text.configure(state="disabled")
        self.text.see("end")


class FereastraPrincipala(tk.Tk):
    """Fereastra principală: leagă tabelele, graficul și panourile de datele aplicației."""

    def __init__(self):
        super().__init__(className="MonitorFinanciar")
        # Aceeași scară pe orice ecran (96 de puncte pe inch), ca Tk și matplotlib să coincidă
        self.tk.call("tk", "scaling", 96 / 72)
        self.title("Monitor Financiar – cotații și predicții")
        self.geometry("1280x700")
        self.minsize(1260, 690)
        stil.configureaza_stilul(self)

        # Componentele care se ocupă de date și de calcule
        self.client = ClientApi()
        self.stocare = Stocare()
        self.procesor = ProcesorDate()
        self.predictor = Predictor()
        # Un singur fir de execuție suplimentar: sarcinile din fundal rulează pe rând
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.sarcini = []

        # Datele păstrate în memorie
        self.cotatii = {}
        self.istorice = {}
        self.categorie_curenta = None
        self.simbol_curent = None
        self.titlu_curent = ""
        self.serie_curenta = None
        self.analiza = None
        self.predictii = None
        self.date_viitoare = None

        self._construieste_antetul()
        self._construieste_bara_de_stare()
        corp = ttk.Frame(self, padding=(12, 0, 12, 4))
        corp.pack(fill="both", expand=True)
        self._construieste_partea_stanga(corp)
        self._construieste_partea_dreapta(corp)

        self.protocol("WM_DELETE_WINDOW", self._inchide)
        self._afiseaza_cotatiile_salvate()
        self._actualizeaza_cotatii()
        self._verifica_sarcini()
        self.after(configurare.INTERVAL_ACTUALIZARE, self._actualizare_automata)
        # La pornire este afișat primul element din primul tabel
        prima_categorie = list(configurare.CATEGORII)[0]
        self.tabele[prima_categorie].selecteaza_primul()

    # ----- Construirea interfeței -----

    def _construieste_antetul(self):
        """Creează antetul cu titlul aplicației și butoanele principale."""
        antet = ttk.Frame(self, padding=(12, 10))
        antet.pack(fill="x")
        ttk.Label(antet, text="Monitor Financiar", style="Titlu.TLabel").pack(side="left")
        # Butoanele așezate la dreapta apar de la dreapta spre stânga, în ordinea creării
        buton = ttk.Button(antet, text="Jurnal", command=self._deschide_jurnalul)
        buton.pack(side="right")
        buton = ttk.Button(antet, text="Exportă datele", command=self._exporta_seria)
        buton.pack(side="right", padx=8)
        buton = ttk.Button(antet, text="Importă date dintr-un fișier", command=self._importa_seria)
        buton.pack(side="right")
        buton = ttk.Button(antet, text="Actualizează datele", command=self._actualizeaza_tot)
        buton.pack(side="right", padx=8)

    def _construieste_bara_de_stare(self):
        """Creează bara de jos, care arată starea conexiunii și activitatea din fundal."""
        bara = ttk.Frame(self, padding=(12, 4, 12, 8))
        bara.pack(side="bottom", fill="x")
        self.punct_stare = ttk.Label(bara, text="●", foreground=stil.TEXT_SECUNDAR)
        self.punct_stare.pack(side="left")
        # Până la primul răspuns al serviciilor, eticheta rămâne fără text
        self.eticheta_stare = ttk.Label(bara, style="Secundar.TLabel")
        self.eticheta_stare.pack(side="left", padx=6)
        # Bara de progres este afișată doar cât timp există sarcini în fundal
        self.bara_progres = ttk.Progressbar(bara, mode="indeterminate", length=160)

    def _construieste_partea_stanga(self, corp):
        """Creează tabelele cu cotații (câte unul pe tab) și panoul cu indicatori."""
        # Partea stângă are lățime fixă, pentru ca fereastra să nu se rearanjeze la fiecare text
        stanga = ttk.Frame(corp, width=stil.latime_text(63))
        stanga.pack(side="left", fill="y", padx=(0, 12))
        stanga.pack_propagate(False)

        self.caiet = ttk.Notebook(stanga)
        self.caiet.pack(fill="x")
        self.tabele = {}
        for categorie in configurare.CATEGORII:
            tabel = TabelCotatii(self.caiet, categorie, self._alege_element)
            self.caiet.add(tabel, text=configurare.CATEGORII[categorie])
            self.tabele[categorie] = tabel
        self.caiet.bind("<<NotebookTabChanged>>", self._la_schimbarea_tabului)

        self.panou_indicatori = PanouIndicatori(stanga)
        self.panou_indicatori.pack(fill="x", pady=(10, 0))

    def _construieste_partea_dreapta(self, corp):
        """Creează opțiunile de analiză, graficul și panoul cu predicții."""
        dreapta = ttk.Frame(corp)
        dreapta.pack(side="left", fill="both", expand=True)

        optiuni = ttk.Frame(dreapta)
        optiuni.pack(fill="x", pady=(0, 8))
        ttk.Label(optiuni, text="Perioadă:").pack(side="left")
        self.lista_perioade = ttk.Combobox(
            optiuni, values=list(configurare.PERIOADE), state="readonly", width=13
        )
        self.lista_perioade.set(configurare.PERIOADA_IMPLICITA)
        self.lista_perioade.bind("<<ComboboxSelected>>", self._la_schimbarea_perioadei)
        self.lista_perioade.pack(side="left", padx=(6, 14))
        self.cu_medii = tk.BooleanVar(value=True)
        bifa = ttk.Checkbutton(
            optiuni, text="Medii mobile", variable=self.cu_medii, command=self._redeseneaza
        )
        bifa.pack(side="left")

        buton = ttk.Button(
            optiuni, text="Generează predicții", style="Accent.TButton",
            command=self._genereaza_predictii,
        )
        buton.pack(side="right")
        self.lista_orizonturi = ttk.Combobox(
            optiuni, values=configurare.ORIZONTURI, state="readonly", width=4
        )
        self.lista_orizonturi.set(configurare.ORIZONT_IMPLICIT)
        self.lista_orizonturi.bind("<<ComboboxSelected>>", self._la_schimbarea_orizontului)
        self.lista_orizonturi.pack(side="right", padx=(6, 10))
        ttk.Label(optiuni, text="Orizont (zile):").pack(side="right")

        self.panou_predictii = PanouPredictii(dreapta)
        self.panou_predictii.pack(side="bottom", fill="x", pady=(8, 0))
        self.grafic = PanouGrafic(dreapta)
        self.grafic.pack(fill="both", expand=True)

    # ----- Sarcinile din fundal -----

    def _adauga_sarcina(self, sarcina):
        """Reține o sarcină pornită în fundal și afișează bara de progres."""
        self.sarcini.append(sarcina)
        self.bara_progres.pack(side="right")
        self.bara_progres.start(12)

    def _verifica_sarcini(self):
        """Verifică de zece ori pe secundă dacă prima sarcină din listă s-a încheiat."""
        self.after(100, self._verifica_sarcini)
        if len(self.sarcini) == 0:
            return

        if not self.sarcini[0]["viitor"].done():
            return

        sarcina = self.sarcini.pop(0)
        if len(self.sarcini) == 0:
            self.bara_progres.stop()
            self.bara_progres.pack_forget()
        if sarcina["tip"] == "cotatii":
            self._primeste_cotatii(sarcina)
        elif sarcina["tip"] == "istoric":
            self._primeste_istoric(sarcina)
        else:
            self._primeste_predictii(sarcina)

    def _arata_starea(self, online):
        """Arată în bara de stare dacă ultima descărcare a reușit (online) sau nu (offline)."""
        if online:
            self.punct_stare.configure(foreground=stil.CRESTERE)
            self.eticheta_stare.configure(text="Online")
        else:
            self.punct_stare.configure(foreground=stil.SCADERE)
            self.eticheta_stare.configure(text="Offline")

    def _arata_esecul(self, eroare):
        """Notează în jurnal o descărcare nereușită și arată în bara de stare „Offline”."""
        self.stocare.scrie_jurnal(f"{eroare} [{eroare.detalii}]")
        self._arata_starea(False)

    # ----- Cotațiile curente -----

    def _afiseaza_cotatiile_salvate(self):
        """La pornire, afișează imediat cotațiile salvate local la rularea precedentă."""
        for categorie in configurare.CATEGORII:
            cotatii, moment = self.stocare.incarca_cotatii(categorie)
            if cotatii is not None:
                self._afiseaza_cotatii(categorie, cotatii, f"Date salvate local la {moment}")

    def _actualizeaza_cotatii(self):
        """Pornește în fundal descărcarea cotațiilor pentru fiecare categorie."""
        for categorie in configurare.CATEGORII:
            viitor = self.executor.submit(self.client.descarca_cotatii, categorie)
            sarcina = {"tip": "cotatii", "viitor": viitor, "categorie": categorie}
            self._adauga_sarcina(sarcina)

    def _actualizare_automata(self):
        """Actualizează cotațiile la intervale regulate, cât timp aplicația este deschisă."""
        self._actualizeaza_cotatii()
        self.after(configurare.INTERVAL_ACTUALIZARE, self._actualizare_automata)

    def _actualizeaza_tot(self):
        """Actualizează cotațiile și descarcă din nou istoricul elementului afișat."""
        self.istorice = {}
        self._actualizeaza_cotatii()
        if self.categorie_curenta is not None:
            self._cere_istoricul(self.categorie_curenta, self.simbol_curent)

    def _primeste_cotatii(self, sarcina):
        """Preia cotațiile descărcate; dacă descărcarea a eșuat, rămân cele salvate local."""
        categorie = sarcina["categorie"]
        try:
            cotatii = sarcina["viitor"].result()
            moment = self.stocare.salveaza_cotatii(categorie, cotatii)
            self.stocare.scrie_jurnal(f"{configurare.CATEGORII[categorie]}: cotații actualizate")
            self._arata_starea(True)
            self._afiseaza_cotatii(categorie, cotatii, f"Actualizate la {moment}")
        except EroareDescarcare as eroare:
            # Sub tabel rămâne scris că actualizarea nu a reușit, orice ar apărea apoi
            # în bara de stare
            cotatii, moment = self.stocare.incarca_cotatii(categorie)
            self._arata_esecul(eroare)
            if cotatii is None:
                self.tabele[categorie].afiseaza_mesaj("Nu există cotații salvate local.")
            else:
                sursa = f"Actualizare nereușită · date salvate la {moment}"
                self._afiseaza_cotatii(categorie, cotatii, sursa)

    def _afiseaza_cotatii(self, categorie, cotatii, sursa):
        """Prelucrează cotațiile și le afișează în tabelul categoriei lor."""
        cotatii = self.procesor.prelucreaza_cotatii(cotatii)
        self.cotatii[categorie] = cotatii
        rezumat = self.procesor.rezumat_piata(cotatii)
        self.tabele[categorie].afiseaza(cotatii, rezumat, sursa)

    # ----- Elementul afișat și istoricul lui -----

    def _categoria_vizibila(self):
        """Întoarce categoria al cărei tabel este afișat în acest moment."""
        return list(configurare.CATEGORII)[self.caiet.index("current")]

    def _la_schimbarea_tabului(self, eveniment):
        """Graficul urmează tabelul vizibil: arată rândul selectat în el sau primul rând."""
        categorie = self._categoria_vizibila()
        simbol = self.tabele[categorie].simbol_selectat()
        if simbol is None:
            self.tabele[categorie].selecteaza_primul()
        else:
            self._alege_element(categorie, simbol)

    def _alege_element(self, categorie, simbol):
        """Afișează elementul ales: din memorie, dacă există, altfel îl descarcă."""
        if categorie == self.categorie_curenta and simbol == self.simbol_curent:
            return

        self.categorie_curenta = categorie
        self.simbol_curent = simbol
        self.titlu_curent = f"{configurare.ELEMENTE[categorie][simbol]} ({simbol})"
        cheie = f"{categorie}/{simbol}"
        if cheie in self.istorice:
            self.serie_curenta = self.istorice[cheie]
            self._afiseaza_seria()
        else:
            self.serie_curenta = None
            self.analiza = None
            self.panou_indicatori.goleste()
            self._sterge_predictiile()
            self.grafic.afiseaza_mesaj(f"Se descarcă istoricul pentru {self.titlu_curent}…")
            self._cere_istoricul(categorie, simbol)

    def _cere_istoricul(self, categorie, simbol):
        """Pornește în fundal descărcarea istoricului unui element."""
        viitor = self.executor.submit(self.client.descarca_istoric, categorie, simbol)
        sarcina = {"tip": "istoric", "viitor": viitor, "categorie": categorie, "simbol": simbol}
        self._adauga_sarcina(sarcina)

    def _primeste_istoric(self, sarcina):
        """Preia istoricul descărcat și îl adaugă la cel salvat; la eșec îl folosește pe acesta."""
        categorie = sarcina["categorie"]
        simbol = sarcina["simbol"]
        serie = self.stocare.incarca_istoric(categorie, simbol)
        try:
            serie_noua = sarcina["viitor"].result()
            # Istoricul nou este combinat cu cel acumulat deja în fișierul local
            serie = self.procesor.combina_serii(serie, serie_noua)
            self.stocare.salveaza_istoric(categorie, simbol, serie)
            self.stocare.scrie_jurnal(f"{simbol}: istoric actualizat (valori: {len(serie)})")
            self.istorice[f"{categorie}/{simbol}"] = serie
            self._arata_starea(True)
        except EroareDescarcare as eroare:
            self._arata_esecul(eroare)

        # Rezultatul este afișat doar dacă elementul este încă cel ales de utilizator
        if categorie != self.categorie_curenta or simbol != self.simbol_curent:
            return

        if serie is None:
            mesaj = (
                f"Nu există date salvate pentru {self.titlu_curent}.\n"
                "Apăsați „Actualizează datele” pentru o nouă încercare."
            )
            self.grafic.afiseaza_mesaj(mesaj)
            return

        self.serie_curenta = serie
        self._afiseaza_seria()

    # ----- Analiza seriei afișate -----

    def _afiseaza_seria(self):
        """Analizează seria curentă pe perioada aleasă și afișează indicatorii și graficul."""
        zile_perioada = configurare.PERIOADE[self.lista_perioade.get()]
        self.analiza = self.procesor.analizeaza(self.serie_curenta, zile_perioada)
        indicatori = self.analiza["indicatori"]

        # Pentru prețurile în dolari este calculat și echivalentul în lei, la cursul BNR
        indicatori["pret_in_lei"] = math.nan
        categorie_in_dolari = self.categorie_curenta in configurare.CATEGORII_IN_DOLARI
        if categorie_in_dolari and "valute" in self.cotatii:
            indicatori["pret_in_lei"] = self.procesor.pret_in_lei(
                indicatori["ultima_valoare"], self.cotatii["valute"]
            )

        zile = self.analiza["date"]
        self.panou_indicatori.afiseaza(indicatori, zile[0], zile[-1])
        # Predicțiile vechi nu se mai potrivesc cu analiza nouă
        self._sterge_predictiile()
        self._redeseneaza()

    def _la_schimbarea_perioadei(self, eveniment):
        """Când se alege altă perioadă, analiza este refăcută."""
        if self.serie_curenta is not None:
            self._afiseaza_seria()

    def _redeseneaza(self):
        """Redesenează graficul cu analiza curentă și cu predicțiile, dacă există."""
        if self.analiza is None:
            return

        # O serie importată nu are categorie
        unitate = configurare.UNITATI.get(self.categorie_curenta, "Valoare")
        self.grafic.deseneaza(
            self.titlu_curent, unitate, self.analiza, self.cu_medii.get(),
            self.predictii, self.date_viitoare,
        )

    # ----- Predicțiile -----

    def _genereaza_predictii(self):
        """Verifică orizontul ales și pornește în fundal calculul predicțiilor."""
        if self.analiza is None:
            messagebox.showinfo("Predicții", MESAJ_FARA_DATE, parent=self)
            return

        numar_zile = int(self.lista_orizonturi.get())
        preturi = self.analiza["preturi"]

        # Orizontul nu poate fi mai lung decât numărul de valori din perioada analizată
        if numar_zile > len(preturi):
            mesaj = (
                f"Perioada aleasă conține prea puține valori ({len(preturi)}) pentru un "
                f"orizont de {text_zile(numar_zile)}. Alegeți o perioadă mai lungă "
                "sau un orizont mai scurt."
            )
            messagebox.showinfo("Predicții", mesaj, parent=self)
            return

        self.panou_predictii.afiseaza_mesaj("Se calculează predicțiile…")
        viitor = self.executor.submit(self.predictor.genereaza_predictii, preturi, numar_zile)
        sarcina = {
            "tip": "predictii",
            "viitor": viitor,
            "analiza": self.analiza,
            "numar_zile": numar_zile,
        }
        self._adauga_sarcina(sarcina)

    def _primeste_predictii(self, sarcina):
        """Preia predicțiile calculate în fundal și le afișează în tabel și pe grafic."""
        # Predicțiile sunt ignorate dacă între timp s-a schimbat seria analizată
        if sarcina["analiza"] is not self.analiza:
            return

        numar_zile = sarcina["numar_zile"]
        self.predictii = sarcina["viitor"].result()
        self.date_viitoare = self.procesor.date_viitoare(self.analiza["date"], numar_zile)
        pret_curent = self.analiza["preturi"][-1]
        data_tinta = self.date_viitoare[-1]
        self.panou_predictii.afiseaza(self.predictii, pret_curent, data_tinta, numar_zile)
        mesaj = (
            f"{self.titlu_curent}: predicții pe {text_zile(numar_zile)} de tranzacționare "
            f"(perioada {self.lista_perioade.get()}); {text_ecuatie(self.predictii['ecuatie'])}"
        )
        self.stocare.scrie_jurnal(mesaj)
        self._redeseneaza()

    def _la_schimbarea_orizontului(self, eveniment):
        """Când se alege alt orizont, predicțiile afișate nu mai sunt valabile."""
        self._sterge_predictiile()
        self._redeseneaza()

    def _sterge_predictiile(self):
        """Șterge predicțiile din memorie și din panoul de predicții."""
        self.predictii = None
        self.date_viitoare = None
        self.panou_predictii.goleste()

    # ----- Importul, exportul și jurnalul -----

    def _importa_seria(self):
        """Încarcă o serie istorică dintr-un fișier CSV sau JSON ales de utilizator."""
        cale = filedialog.askopenfilename(
            parent=self, title="Importă date dintr-un fișier",
            initialdir=configurare.DIRECTOR_EXEMPLE,
            filetypes=[("Fișiere CSV și JSON", "*.csv *.json")],
        )
        # Fereastra de alegere a fost închisă fără alegerea unui fișier
        if len(cale) == 0:
            return

        serie = self.stocare.citeste_serie(cale)
        # Seria importată nu aparține niciunei categorii, deci niciun rând nu rămâne selectat
        for categorie in self.tabele:
            self.tabele[categorie].deselecteaza()
        self.categorie_curenta = None
        self.simbol_curent = os.path.basename(cale)
        self.titlu_curent = f"Serie importată: {self.simbol_curent}"
        self.serie_curenta = serie
        self.stocare.scrie_jurnal(f"Serie importată din {cale} (valori: {len(serie)})")
        self._afiseaza_seria()

    def _exporta_seria(self):
        """Salvează istoricul elementului afișat într-un fișier CSV sau JSON."""
        if self.serie_curenta is None:
            messagebox.showinfo("Export", MESAJ_FARA_DATE, parent=self)
            return

        # Dacă numele ales nu are extensie, fereastra de salvare adaugă extensia tipului ales
        cale = filedialog.asksaveasfilename(
            parent=self, title="Exportă datele",
            filetypes=[("Fișier CSV", "*.csv"), ("Fișier JSON", "*.json")],
        )
        # Fereastra de alegere a fost închisă fără alegerea unui fișier
        if len(cale) == 0:
            return

        self.stocare.scrie_serie(cale, self.serie_curenta)
        self.stocare.scrie_jurnal(f"{self.titlu_curent}: serie exportată în {cale}")
        text = f"Seria a fost exportată în {cale} (valori: {len(self.serie_curenta)})."
        messagebox.showinfo("Export", text, parent=self)

    def _deschide_jurnalul(self):
        """Deschide fereastra cu jurnalul de activitate."""
        FereastraJurnal(self, self.stocare)

    def _inchide(self):
        """Oprește sarcinile din fundal și închide aplicația."""
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.destroy()
