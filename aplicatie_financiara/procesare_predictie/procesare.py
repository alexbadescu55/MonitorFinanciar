"""Prelucrarea datelor financiare: combinarea seriilor și calculul indicatorilor.

Modulul primește și întoarce liste și dicționare obișnuite; tabelele pandas și
vectorii numpy sunt folosiți doar în interiorul lui.
"""

import datetime
import math

import numpy as np
import pandas as pd

from aplicatie_financiara import configurare

# Numărul de zile de tranzacționare dintr-un an: bursele sunt închise în weekend,
# iar criptomonedele se tranzacționează în fiecare zi
ZILE_BURSA_PE_AN = 252
ZILE_CALENDAR_PE_AN = 365


def contine_weekend(zile):
    """Verifică dacă printre zilele primite (texte AAAA-LL-ZZ) există sâmbete sau duminici."""
    for zi in zile:
        # weekday() întoarce 5 pentru sâmbătă și 6 pentru duminică
        if datetime.date.fromisoformat(zi).weekday() >= 5:
            return True
    return False


class ProcesorDate:
    """Prelucrează cotațiile și seriile istorice de prețuri."""

    def __init__(self):
        # Numărul de zile pe care se calculează cele două medii mobile
        self.fereastra_scurta = configurare.FEREASTRA_SCURTA
        self.fereastra_lunga = configurare.FEREASTRA_LUNGA

    # ----- Cotațiile curente -----

    def prelucreaza_cotatii(self, cotatii):
        """Adaugă fiecărei cotații variația procentuală față de prețul anterior."""
        tabel = pd.DataFrame(cotatii)
        diferenta = tabel["pret"] - tabel["pret_anterior"]
        # Fiecare variație este rotunjită la două zecimale
        tabel["variatie"] = (diferenta / tabel["pret_anterior"] * 100).round(2)
        return tabel.to_dict("records")

    def rezumat_piata(self, cotatii):
        """Rezumă o categorie: câte elemente cresc, câte scad și care sunt extremele."""
        tabel = pd.DataFrame(cotatii)
        variatii = tabel["variatie"]
        # O comparație are ca rezultat True sau False pentru fiecare cotație,
        # iar sum() numără valorile True
        in_crestere = variatii > 0
        in_scadere = variatii < 0
        return {
            "in_crestere": int(in_crestere.sum()),
            "in_scadere": int(in_scadere.sum()),
            "variatie_medie": float(variatii.mean()),
            "cel_mai_bun": tabel.loc[variatii.idxmax(), "simbol"],
            "cel_mai_slab": tabel.loc[variatii.idxmin(), "simbol"],
        }

    def pret_in_lei(self, pret, cotatii_valute):
        """Transformă în lei un preț exprimat în dolari, folosind cursul BNR."""
        for cotatie in cotatii_valute:
            if cotatie["simbol"] == "USD":
                return pret * cotatie["pret"]
        return math.nan

    # ----- Seriile istorice -----

    def combina_serii(self, serie_veche, serie_noua):
        """Unește două serii istorice; pentru zilele comune sunt păstrate valorile noi."""
        if serie_veche is None:
            return serie_noua
        tabel = pd.concat([pd.DataFrame(serie_veche), pd.DataFrame(serie_noua)])
        tabel = tabel.drop_duplicates(subset="data", keep="last")
        tabel = tabel.sort_values("data")
        return tabel.to_dict("records")

    def analizeaza(self, serie, zile_perioada):
        """Calculează mediile mobile și indicatorii pentru ultimele zile ale unei serii."""
        tabel = pd.DataFrame(serie)
        # Mediile mobile se calculează pe toată seria, înainte de alegerea perioadei
        tabel["medie_scurta"] = tabel["pret"].rolling(self.fereastra_scurta).mean()
        tabel["medie_lunga"] = tabel["pret"].rolling(self.fereastra_lunga).mean()

        ultima_zi = datetime.date.fromisoformat(serie[-1]["data"])
        limita = (ultima_zi - datetime.timedelta(days=zile_perioada)).isoformat()
        # Rămân doar zilele din perioadă; datele AAAA-LL-ZZ pot fi comparate direct ca texte
        in_perioada = tabel["data"] >= limita
        tabel = tabel[in_perioada]

        return {
            "date": tabel["data"].tolist(),
            "preturi": tabel["pret"].tolist(),
            "medie_scurta": tabel["medie_scurta"].tolist(),
            "medie_lunga": tabel["medie_lunga"].tolist(),
            "indicatori": self._calculeaza_indicatori(tabel),
        }

    def _calculeaza_indicatori(self, tabel):
        """Calculează indicatorii financiari ai perioadei analizate."""
        preturi = tabel["pret"].to_numpy()
        # Randamentul zilnic: variația relativă a prețului de la o zi la următoarea
        randamente = np.diff(preturi) / preturi[:-1]
        randament_mediu = float(np.mean(randamente))
        # Volatilitatea: abaterea standard a randamentelor zilnice
        # (ddof=1: formula pentru un eșantion, cu împărțire la n - 1)
        volatilitate = float(np.std(randamente, ddof=1))
        zile_pe_an = ZILE_BURSA_PE_AN
        if contine_weekend(tabel["data"].tolist()):
            zile_pe_an = ZILE_CALENDAR_PE_AN

        medie_scurta = float(tabel["medie_scurta"].iloc[-1])
        medie_lunga = float(tabel["medie_lunga"].iloc[-1])
        # Tendința compară cele două medii mobile din ultima zi, deci nu depinde de perioada aleasă
        if medie_scurta > medie_lunga:
            tendinta = "ascendentă"
        else:
            tendinta = "descendentă"

        return {
            "ultima_valoare": float(preturi[-1]),
            "variatie_perioada": float((preturi[-1] - preturi[0]) / preturi[0] * 100),
            "minim": float(np.min(preturi)),
            "maxim": float(np.max(preturi)),
            "medie": float(np.mean(preturi)),
            "randament_mediu": randament_mediu * 100,
            "volatilitate_zilnica": volatilitate * 100,
            "volatilitate_anuala": volatilitate * math.sqrt(zile_pe_an) * 100,
            "medie_scurta": medie_scurta,
            "medie_lunga": medie_lunga,
            "tendinta": tendinta,
        }

    def date_viitoare(self, zile, numar_zile):
        """Întoarce datele celor numar_zile zile de tranzacționare de după ultima zi din listă."""
        # Dacă seria conține zile de weekend, înseamnă că piața este deschisă zilnic (criptomonede)
        piata_zilnica = contine_weekend(zile)
        zi = datetime.date.fromisoformat(zile[-1])
        rezultat = []
        while len(rezultat) < numar_zile:
            zi = zi + datetime.timedelta(days=1)
            if piata_zilnica or zi.weekday() < 5:
                rezultat.append(zi.isoformat())
        return rezultat
