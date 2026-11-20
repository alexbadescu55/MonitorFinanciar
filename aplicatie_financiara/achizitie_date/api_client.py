"""Preluarea datelor financiare de la serviciile web, prin protocolul HTTP.

Datele sunt livrate celorlalte componente ale aplicației în două forme simple:
- cotații: listă de dicționare cu cheile simbol, denumire, pret și pret_anterior;
- serie istorică: listă de dicționare cu cheile data (AAAA-LL-ZZ) și pret, ordonată cronologic.
"""

import time

import requests

from aplicatie_financiara import configurare

# Adresele serviciilor web interogate
URL_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/"


class EroareDescarcare(Exception):
    """Eroare semnalată atunci când datele nu pot fi obținute din rețea."""

    def __init__(self, mesaj, detalii):
        super().__init__(mesaj)
        # Textul tehnic al erorii, păstrat pentru jurnalul de activitate
        self.detalii = detalii


def data_din_secunde(secunde):
    """Transformă un timestamp într-o dată AAAA-LL-ZZ."""
    return time.strftime("%Y-%m-%d", time.gmtime(secunde))


def construieste_serie(valori):
    """Transformă dicționarul {data: pret} într-o serie ordonată cronologic."""
    serie = []
    for data in sorted(valori):
        serie.append({"data": data, "pret": round(float(valori[data]), 6)})
    return serie


class ClientApi:
    """Descarcă cotațiile curente și seriile istorice de la serviciile web."""

    def __init__(self):
        # Yahoo Finance acceptă doar cererile care par trimise de un browser
        self.antete = {"User-Agent": "Mozilla/5.0"}
        # Timpul maxim de așteptare a unui răspuns, în secunde
        self.timp_asteptare = 10

    def descarca_cotatii(self, categorie):
        """Întoarce prețul curent și prețul anterior pentru elementele unei categorii."""
        try:
            if categorie == "actiuni":
                return self._cotatii_actiuni()
            raise ValueError(f"Categorie neimplementată încă: {categorie}")
        except requests.RequestException as eroare:
            # Fără conexiune sau cu o cerere refuzată, fereastra va folosi datele salvate local
            titlu = configurare.CATEGORII[categorie]
            raise EroareDescarcare(f"{titlu}: datele nu au putut fi descărcate", str(eroare))

    def descarca_istoric(self, categorie, simbol):
        """Întoarce seria istorică de prețuri zilnice a unui element."""
        try:
            if categorie == "actiuni":
                return self._serie_yahoo(simbol, "2y")
            raise ValueError(f"Categorie neimplementată încă: {categorie}")
        except requests.RequestException as eroare:
            raise EroareDescarcare(f"{simbol}: datele nu au putut fi descărcate", str(eroare))

    # ----- Acțiuni: Yahoo Finance (răspuns JSON) -----

    def _cotatii_actiuni(self):
        """Citește pentru fiecare acțiune ultimele două prețuri de închidere."""
        cotatii = []
        for simbol in configurare.ELEMENTE["actiuni"]:
            serie = self._serie_yahoo(simbol, "5d")
            cotatii.append(self._cotatie("actiuni", simbol, serie[-1]["pret"], serie[-2]["pret"]))
        return cotatii

    def _serie_yahoo(self, simbol, perioada):
        """Descarcă prețurile zilnice de închidere ale unei acțiuni."""
        raspuns = self._cere(URL_YAHOO + simbol, {"range": perioada, "interval": "1d"})
        rezultat = raspuns.json()["chart"]["result"][0]
        momente = rezultat["timestamp"]
        preturi = rezultat["indicators"]["quote"][0]["close"]
        valori = {}
        for pozitie in range(len(momente)):
            # În zilele fără tranzacții, prețul lipsește din răspuns
            if preturi[pozitie] is not None:
                valori[data_din_secunde(momente[pozitie])] = preturi[pozitie]
        return construieste_serie(valori)

    # ----- Metode ajutătoare -----

    def _cere(self, adresa, parametri=None):
        """Trimite o cerere HTTP de tip GET și întoarce răspunsul serverului."""
        raspuns = requests.get(
            adresa, params=parametri, headers=self.antete, timeout=self.timp_asteptare
        )
        # Un cod de eroare primit de la server (de exemplu 404) este transformat în excepție
        raspuns.raise_for_status()
        return raspuns

    def _cotatie(self, categorie, simbol, pret, pret_anterior):
        """Construiește cotația unui element."""
        return {
            "simbol": simbol,
            "denumire": configurare.ELEMENTE[categorie][simbol],
            "pret": round(float(pret), 6),
            "pret_anterior": round(float(pret_anterior), 6),
        }
