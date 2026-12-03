"""Predicții ale evoluției prețurilor: metodă numerică, rezolvare simbolică și simulare.

Modulul primește o listă de prețuri și întoarce liste obișnuite; vectorii numpy și
expresiile sympy sunt folosite doar în interiorul lui.
"""

import math
import random

import numpy as np
import simpy
import sympy


class ScenariuPiata:
    """Un scenariu posibil de evoluție a prețului, simulat cu SimPy."""

    def __init__(self, pret_initial, randament_mediu, volatilitate, socuri, zile_intre_socuri):
        self.pret = pret_initial
        self.randament_mediu = randament_mediu
        self.volatilitate = volatilitate
        self.socuri = socuri
        self.zile_intre_socuri = zile_intre_socuri
        self.traiectorie = [pret_initial]

    def variatii_zilnice(self, mediu, numar_zile):
        """Proces SimPy: în fiecare zi, prețul se modifică printr-o variație aleatoare."""
        for zi in range(numar_zile):
            # yield oprește procesul aici până când, în simulare, trece o zi
            yield mediu.timeout(1)
            randament = random.gauss(self.randament_mediu, self.volatilitate)
            self.pret = self.pret * math.exp(randament)
            self.traiectorie.append(self.pret)

    def socuri_de_piata(self, mediu):
        """Proces SimPy: la intervale aleatoare apare o variație neobișnuit de mare."""
        while True:
            # Până la următorul șoc trece un timp aleator, în medie, zile_intre_socuri zile
            zile_pana_la_soc = random.expovariate(1 / self.zile_intre_socuri)
            yield mediu.timeout(zile_pana_la_soc)
            soc = random.choice(self.socuri)
            self.pret = self.pret * math.exp(soc)

    def ruleaza(self, numar_zile):
        """Rulează simularea și întoarce prețul de la sfârșitul fiecărei zile."""
        mediu = simpy.Environment()
        proces_zilnic = mediu.process(self.variatii_zilnice(mediu, numar_zile))
        mediu.process(self.socuri_de_piata(mediu))
        # Simularea se oprește când procesul zilnic a parcurs toate zilele
        mediu.run(until=proces_zilnic)
        return self.traiectorie


class Predictor:
    """Estimează evoluția viitoare a unui preț prin trei metode diferite."""

    def __init__(self):
        # Ponderea unei variații zilnice scade cu acest factor pentru fiecare
        # zi de vechime, iar tendința se diminuează cu factorul de amortizare
        self.pondere_vechime = 0.95
        self.amortizare = 0.9
        self.procent_tinta = 5
        self.numar_scenarii = 1000
        # Procentul variațiilor considerate șocuri
        self.procent_socuri = 5

    def genereaza_predictii(self, preturi, numar_zile):
        """Aplică cele trei metode; fiecare listă rezultată începe cu ultimul preț cunoscut."""
        predictii = {"trend_recent": self.trend_recent(preturi, numar_zile)}
        predictii.update(self.trend_simbolic(preturi, numar_zile))
        predictii.update(self.simulare(preturi, numar_zile))
        return predictii

    # ----- Metoda numerică (NumPy) -----

    def trend_recent(self, preturi, numar_zile):
        """Continuă variația zilnică medie din ultima perioadă, care se diminuează treptat."""
        variatii = np.diff(preturi)
        # Medie ponderată: cu cât o variație este mai veche, cu atât contează mai puțin
        vechime = np.arange(len(variatii) - 1, -1, -1)
        ponderi = self.pondere_vechime ** vechime
        variatie_medie = np.average(variatii, weights=ponderi)
        # Pasul fiecărei zile viitoare este mai mic decât cel al zilei anterioare
        factori_amortizare = self.amortizare ** np.arange(1, numar_zile + 1)
        pasi = variatie_medie * factori_amortizare
        pret_curent = preturi[-1]
        preturi_viitoare = pret_curent + np.cumsum(pasi)
        valori = np.append(pret_curent, preturi_viitoare)
        # Un preț nu poate fi negativ
        return np.maximum(valori, 0).tolist()

    # ----- Rezolvarea simbolică (SymPy) -----

    def trend_simbolic(self, preturi, numar_zile):
        """Determină cu SymPy panta dreptei de trend și rezolvă ecuația predicției."""
        a, b, t = sympy.symbols("a b t")
        # Suma pătratelor diferențelor dintre dreapta a*zi + b și prețurile reale
        eroare = 0
        for zi in range(len(preturi)):
            diferenta = a * zi + b - preturi[zi]
            eroare = eroare + diferenta ** 2
        # Eroarea este minimă acolo unde derivatele ei în raport cu a și b sunt zero
        derivata_a = sympy.diff(eroare, a)
        derivata_b = sympy.diff(eroare, b)
        solutie = sympy.solve([derivata_a, derivata_b], [a, b])
        panta = solutie[a]

        # Predicția pornește de la ultimul preț și urmează panta trendului
        # (t reprezintă numărul de zile)
        pret_curent = preturi[-1]
        predictie = pret_curent + panta * t
        valori = []
        for zi in range(numar_zile + 1):
            pret_estimat = float(predictie.subs(t, zi))
            valori.append(max(pret_estimat, 0.0))

        # Ecuația P(t) = țintă arată în câte zile se modifică prețul cu procentul-țintă
        if panta > 0:
            tinta = pret_curent * (1 + self.procent_tinta / 100)
        else:
            tinta = pret_curent * (1 - self.procent_tinta / 100)
        ecuatie_tinta = sympy.Eq(predictie, tinta)
        radacini = sympy.solve(ecuatie_tinta, t)
        zile_pana_la_tinta = math.ceil(float(radacini[0]))

        # Numerele foarte mici sunt scrise cu zecimale, nu în forma 1.1e-6
        ecuatie = "P(t) = " + sympy.sstr(sympy.N(predictie, 6), min=-12)
        return {
            "trend_liniar": valori,
            "ecuatie": ecuatie,
            "tinta": tinta,
            "zile_pana_la_tinta": zile_pana_la_tinta,
        }

    # ----- Simularea de procese (SimPy și random) -----

    def simulare(self, preturi, numar_zile):
        """Rulează mai multe scenarii aleatoare și întoarce scenariul median și intervalul."""
        # Randamentul logaritmic zilnic: ln(prețul de azi / prețul de ieri)
        randamente = np.diff(np.log(preturi))

        # Șocurile sunt variațiile zilnice cele mai îndepărtate de medie
        abateri = np.abs(randamente - np.mean(randamente))
        prag = np.percentile(abateri, 100 - self.procent_socuri)
        obisnuite = []
        socuri = []
        for pozitie in range(len(randamente)):
            # Cea mai mare abatere este cel puțin egală cu pragul, deci există mereu un șoc
            if abateri[pozitie] >= prag:
                socuri.append(float(randamente[pozitie]))
            else:
                obisnuite.append(float(randamente[pozitie]))

        zile_intre_socuri = len(randamente) / len(socuri)
        randament_mediu = float(np.mean(obisnuite))
        # ddof=1: formula abaterii standard pentru un eșantion (împărțire la n - 1)
        volatilitate = float(np.std(obisnuite, ddof=1))

        # Generatorul pornește mereu din același punct: aceleași date dau aceleași scenarii
        random.seed(1)
        traiectorii = []
        for numar in range(self.numar_scenarii):
            scenariu = ScenariuPiata(
                preturi[-1], randament_mediu, volatilitate, socuri, zile_intre_socuri
            )
            traiectorii.append(scenariu.ruleaza(numar_zile))
        # Pentru fiecare zi: valoarea de mijloc și limitele între care se află 90% din scenarii
        traiectorii = np.array(traiectorii)
        return {
            "simulare_median": np.percentile(traiectorii, 50, axis=0).tolist(),
            "simulare_limita_jos": np.percentile(traiectorii, 5, axis=0).tolist(),
            "simulare_limita_sus": np.percentile(traiectorii, 95, axis=0).tolist(),
            "numar_scenarii": self.numar_scenarii,
            "numar_socuri": len(socuri),
        }
