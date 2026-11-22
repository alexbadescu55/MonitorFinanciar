"""Gestiunea fișierelor locale: datele salvate, importul, exportul și jurnalul de activitate."""

import csv
import datetime
import json
import os

from aplicatie_financiara import configurare


class Stocare:
    """Salvează datele financiare în fișiere locale și le citește înapoi."""

    def __init__(self):
        self.director_istoric = configurare.DIRECTOR_ISTORIC
        self.fisier_jurnal = configurare.FISIER_JURNAL
        os.makedirs(self.director_istoric, exist_ok=True)
        self._scurteaza_jurnalul()

    # ----- Cotațiile curente: câte un fișier JSON pentru fiecare categorie -----

    def salveaza_cotatii(self, categorie, cotatii):
        """Salvează cotațiile într-un fișier local și întoarce momentul salvării."""
        moment = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
        continut = {"salvat_la": moment, "cotatii": cotatii}
        with open(self._cale_cotatii(categorie), "w", encoding="utf-8") as fisier:
            json.dump(continut, fisier, ensure_ascii=False, indent=4)
        return moment

    def incarca_cotatii(self, categorie):
        """Citește cotațiile salvate local; întoarce lista lor și momentul salvării."""
        cale = self._cale_cotatii(categorie)
        # La prima rulare, fișierul nu există încă
        if not os.path.exists(cale):
            return None, None
        with open(cale, "r", encoding="utf-8") as fisier:
            continut = json.load(fisier)
        return continut["cotatii"], continut["salvat_la"]

    # ----- Seriile istorice: câte un fișier CSV pentru fiecare element -----

    def salveaza_istoric(self, categorie, simbol, serie):
        """Salvează într-un fișier local seria istorică a unui element."""
        self.scrie_serie(self._cale_istoric(categorie, simbol), serie)

    def incarca_istoric(self, categorie, simbol):
        """Citește seria salvată local a unui element; întoarce None dacă lipsește."""
        cale = self._cale_istoric(categorie, simbol)
        if not os.path.exists(cale):
            return None
        return self.citeste_serie(cale)

    # ----- Citirea și scrierea unei serii, folosite la salvare, la import și la export -----

    def citeste_serie(self, cale):
        """Citește dintr-un fișier CSV sau JSON o serie cu coloanele data și pret."""
        if cale.lower().endswith(".json"):
            with open(cale, "r", encoding="utf-8") as fisier:
                inregistrari = json.loads(fisier.read())
        else:
            with open(cale, "r", newline="", encoding="utf-8") as fisier:
                inregistrari = list(csv.DictReader(fisier))
        serie = []
        for inregistrare in inregistrari:
            # Într-un fișier CSV toate valorile sunt texte, deci prețul este transformat în număr
            serie.append({"data": inregistrare["data"], "pret": float(inregistrare["pret"])})
        return serie

    def scrie_serie(self, cale, serie):
        """Scrie o serie într-un fișier JSON sau CSV, în funcție de extensia aleasă."""
        if cale.lower().endswith(".json"):
            with open(cale, "w", encoding="utf-8") as fisier:
                fisier.write(json.dumps(serie, indent=4) + "\n")
        else:
            with open(cale, "w", newline="", encoding="utf-8") as fisier:
                scriitor = csv.DictWriter(fisier, fieldnames=["data", "pret"], lineterminator="\n")
                scriitor.writeheader()
                scriitor.writerows(serie)

    # ----- Jurnalul de activitate: fișier text, cu câte un eveniment pe linie -----

    def scrie_jurnal(self, mesaj):
        """Adaugă în jurnal o linie formată din momentul curent și mesajul primit."""
        moment = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        with open(self.fisier_jurnal, "a", encoding="utf-8") as fisier:
            fisier.write(f"{moment} | {mesaj}\n")

    def citeste_jurnal(self):
        """Întoarce lista liniilor din jurnal, de la cea mai veche la cea mai nouă."""
        if not os.path.exists(self.fisier_jurnal):
            return []
        with open(self.fisier_jurnal, "r", encoding="utf-8") as fisier:
            return fisier.readlines()

    def _scurteaza_jurnalul(self):
        """Păstrează doar ultimele linii, pentru ca fișierul să nu crească la nesfârșit."""
        linii = self.citeste_jurnal()
        if len(linii) > configurare.LINII_JURNAL:
            with open(self.fisier_jurnal, "w", encoding="utf-8") as fisier:
                fisier.writelines(linii[-configurare.LINII_JURNAL:])

    # ----- Căile fișierelor din date/istoric -----

    def _cale_cotatii(self, categorie):
        """Întoarce calea fișierului JSON cu cotațiile unei categorii."""
        return os.path.join(self.director_istoric, f"cotatii_{categorie}.json")

    def _cale_istoric(self, categorie, simbol):
        """Întoarce calea fișierului CSV cu istoricul unui element."""
        return os.path.join(self.director_istoric, f"istoric_{categorie}_{simbol}.csv")
