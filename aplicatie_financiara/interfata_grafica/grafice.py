"""Desenarea graficelor de evoluție și a curbelor de predicție cu matplotlib."""

import datetime
from tkinter import ttk

import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from aplicatie_financiara import configurare
from aplicatie_financiara.interfata_grafica import stil
from aplicatie_financiara.interfata_grafica.formatare import (
    text_data,
    text_numar,
    text_zile,
    zecimale_pret,
)

# Culorile liniilor din grafic
CULOARE_GRILA = "#e6e9ee"
CULORI = {
    "pret": "#2a78d6",
    "medie_scurta": "#eb6834",
    "medie_lunga": "#1baf7a",
    "trend_recent": "#eda100",
    "trend_liniar": "#e87ba4",
    "simulare": "#008300",
}


def transforma_date(texte):
    """Transformă datele scrise ca text (AAAA-LL-ZZ) în obiecte de tip dată calendaristică."""
    rezultat = []
    for text in texte:
        rezultat.append(datetime.date.fromisoformat(text))
    return rezultat


class PanouGrafic(ttk.Frame):
    """Panou care afișează evoluția prețului unui element și predicțiile."""

    def __init__(self, parinte):
        super().__init__(parinte)
        self.figura = Figure(figsize=(7, 3), dpi=100, facecolor=stil.PANOU, layout="constrained")
        # Numărul de zecimale cu care sunt scrise valorile de pe axa verticală
        self.zecimale_axa = 2
        # Pânza leagă figura matplotlib de fereastra Tkinter
        self.panza = FigureCanvasTkAgg(self.figura, master=self)
        self.panza.get_tk_widget().pack(fill="both", expand=True)
        self.afiseaza_mesaj("Selectați un element din tabel.")

    def afiseaza_mesaj(self, mesaj):
        """Golește graficul și afișează un mesaj în mijlocul lui."""
        self._incepe_desenul()
        self.axe.axis("off")
        self.axe.text(
            0.5, 0.5, mesaj, ha="center", va="center", fontsize=10.5,
            color=stil.TEXT_SECUNDAR, transform=self.axe.transAxes,
        )
        self.panza.draw_idle()

    def deseneaza(self, titlu, unitate, analiza, cu_medii, predictii, date_viitoare):
        """Desenează prețul, mediile mobile și, dacă există, predicțiile."""
        self._incepe_desenul()
        self.zecimale_axa = zecimale_pret(max(analiza["preturi"]))
        date = transforma_date(analiza["date"])
        # zorder mai mare înseamnă că linia prețului este desenată peste celelalte
        self.axe.plot(
            date, analiza["preturi"], color=CULORI["pret"], linewidth=1.8, zorder=3, label="Preț"
        )
        if cu_medii:
            self.axe.plot(
                date, analiza["medie_scurta"], color=CULORI["medie_scurta"], linewidth=1.3,
                label=f"Medie mobilă pe {text_zile(configurare.FEREASTRA_SCURTA)}",
            )
            self.axe.plot(
                date, analiza["medie_lunga"], color=CULORI["medie_lunga"], linewidth=1.3,
                label=f"Medie mobilă pe {text_zile(configurare.FEREASTRA_LUNGA)}",
            )
        if predictii is not None:
            self._deseneaza_predictii(date[-1], date_viitoare, predictii)
        # Punctul care marchează ultima valoare cunoscută
        self.axe.plot(
            date[-1], analiza["preturi"][-1], "o", color=CULORI["pret"], markersize=7,
            markeredgecolor=stil.PANOU, markeredgewidth=2, zorder=4,
        )

        interval = f"{text_data(analiza['date'][0])} – {text_data(analiza['date'][-1])}"
        self._aranjeaza_axele(f"{titlu} · {interval}", unitate)
        # Cu predicții, graficul se termină în ultima zi estimată
        ultima_zi = date[-1]
        if predictii is not None:
            ultima_zi = datetime.date.fromisoformat(date_viitoare[-1])
        self._pune_reperele_datelor(date[0], ultima_zi)
        if cu_medii or predictii is not None:
            # Legenda este așezată sub grafic, în afara zonei cu date
            self.figura.legend(
                loc="outside lower center", ncol=4, frameon=False, fontsize=8,
                labelcolor=stil.TEXT_SECUNDAR,
            )
        self.panza.draw_idle()

    def _incepe_desenul(self):
        """Șterge tot ce era desenat și creează un sistem de axe gol."""
        self.figura.clear()
        self.axe = self.figura.add_subplot()

    def _deseneaza_predictii(self, ultima_zi, date_viitoare, predictii):
        """Desenează cele trei predicții; toate pornesc din ultima valoare cunoscută."""
        zile = [ultima_zi] + transforma_date(date_viitoare)
        # Zona în care se află 90% din scenariile simulate
        self.axe.fill_between(
            zile, predictii["simulare_limita_jos"], predictii["simulare_limita_sus"],
            color=CULORI["simulare"], alpha=0.12, linewidth=0, label="Simulare: 90% din scenarii",
        )
        self.axe.plot(
            zile, predictii["simulare_median"], color=CULORI["simulare"], linewidth=1.6,
            linestyle="--", label="Simulare: mediană",
        )
        self.axe.plot(
            zile, predictii["trend_liniar"], color=CULORI["trend_liniar"], linewidth=1.6,
            linestyle="--", label="Trend liniar",
        )
        self.axe.plot(
            zile, predictii["trend_recent"], color=CULORI["trend_recent"], linewidth=1.6,
            linestyle="--", label="Trend recent",
        )

    def _aranjeaza_axele(self, titlu, unitate):
        """Stabilește titlul, culorile, grila și formatul valorilor de pe axe."""
        self.axe.set_title(titlu, loc="left", fontsize=10.5, fontweight="bold", color=stil.TEXT)
        self.axe.set_ylabel(unitate, fontsize=9, color=stil.TEXT_SECUNDAR)
        self.axe.set_facecolor(stil.PANOU)
        self.axe.grid(True, axis="y", color=CULOARE_GRILA, linewidth=0.8)
        self.axe.set_axisbelow(True)
        for latura in ["top", "right"]:
            self.axe.spines[latura].set_visible(False)
        for latura in ["left", "bottom"]:
            self.axe.spines[latura].set_color(stil.BORDURA)
        self.axe.tick_params(colors=stil.TEXT_SECUNDAR, labelsize=8.5)
        self.axe.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m.%Y"))
        self.axe.yaxis.set_major_formatter(FuncFormatter(self._eticheta_pret))

    def _pune_reperele_datelor(self, prima_zi, ultima_zi):
        """Pune pe axa timpului prima și ultima zi din grafic și trei zile la distanțe egale."""
        # Doar cinci repere, pentru ca datele scrise sub grafic să nu se suprapună
        pas = (ultima_zi - prima_zi) / 4
        repere = []
        for numar in range(5):
            repere.append(prima_zi + pas * numar)
        self.axe.set_xticks(repere)

    def _eticheta_pret(self, valoare, pozitie):
        """Scrie o valoare de pe axa verticală; matplotlib transmite și poziția ei, nefolosită."""
        return text_numar(valoare, self.zecimale_axa)
