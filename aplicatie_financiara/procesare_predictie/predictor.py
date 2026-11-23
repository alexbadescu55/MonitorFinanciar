"""Predicții ale evoluției prețurilor: metodă numerică și rezolvare simbolică.

Modulul primește o listă de prețuri și întoarce liste obișnuite; vectorii numpy și
expresiile sympy sunt folosite doar în interiorul lui.
"""

import math

import numpy as np
import sympy


class Predictor:
    """Estimează evoluția viitoare a unui preț prin metode matematice."""

    def __init__(self):
        # Metoda numerică: ponderea unei variații zilnice scade cu acest factor pentru
        # fiecare zi de vechime, iar tendința se stinge cu factorul de amortizare
        self.pondere_vechime = 0.95
        self.amortizare = 0.9
        # Rezolvarea simbolică: variația (în procente) pentru care se caută ziua atingerii ei
        self.procent_tinta = 5

    def genereaza_predictii(self, preturi, numar_zile):
        """Aplică metodele de estimare; fiecare listă rezultată începe cu ultimul preț cunoscut."""
        predictii = {"trend_recent": self.trend_recent(preturi, numar_zile)}
        predictii.update(self.trend_simbolic(preturi, numar_zile))
        return predictii

    # ----- Metoda numerică (NumPy) -----

    def trend_recent(self, preturi, numar_zile):
        """Continuă variația zilnică medie din ultima perioadă, care se stinge treptat."""
        variatii = np.diff(preturi)
        # Medie ponderată: cu cât o variație este mai veche, cu atât contează mai puțin
        vechime = np.arange(len(variatii) - 1, -1, -1)
        variatie_medie = np.average(variatii, weights=self.pondere_vechime ** vechime)
        # Pasul fiecărei zile viitoare este mai mic decât cel al zilei dinaintea ei
        pasi = variatie_medie * self.amortizare ** np.arange(1, numar_zile + 1)
        valori = np.append(preturi[-1], preturi[-1] + np.cumsum(pasi))
        # Un preț nu poate fi negativ
        return np.maximum(valori, 0).tolist()

    # ----- Rezolvarea simbolică (SymPy) -----

    def trend_simbolic(self, preturi, numar_zile):
        """Determină cu SymPy panta dreptei de trend și rezolvă ecuația predicției."""
        a, b, t = sympy.symbols("a b t")
        # Suma pătratelor diferențelor dintre dreapta a*zi + b și prețurile reale
        eroare = 0
        for zi in range(len(preturi)):
            eroare = eroare + (a * zi + b - float(preturi[zi])) ** 2
        # Eroarea este minimă acolo unde derivatele ei în raport cu a și b sunt zero
        solutie = sympy.solve([sympy.diff(eroare, a), sympy.diff(eroare, b)], [a, b])
        panta = solutie[a]

        # Predicția pornește de la ultimul preț și urmează panta trendului (t = numărul de zile)
        pret_curent = float(preturi[-1])
        predictie = pret_curent + panta * t
        valori = []
        for zi in range(numar_zile + 1):
            valori.append(max(float(predictie.subs(t, zi)), 0.0))

        # Ecuația P(t) = țintă arată în câte zile se modifică prețul cu procentul-țintă
        if panta > 0:
            tinta = pret_curent * (1 + self.procent_tinta / 100)
        else:
            tinta = pret_curent * (1 - self.procent_tinta / 100)
        radacini = sympy.solve(sympy.Eq(predictie, tinta), t)
        zile_pana_la_tinta = math.ceil(float(radacini[0]))

        # min=-12: și numerele foarte mici sunt scrise cu zecimale, nu în forma 1.1e-6
        ecuatie = "P(t) = " + sympy.sstr(sympy.N(predictie, 6), min=-12)
        return {
            "trend_liniar": valori,
            "ecuatie": ecuatie,
            "tinta": tinta,
            "zile_pana_la_tinta": zile_pana_la_tinta,
        }
