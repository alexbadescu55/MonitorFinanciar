"""Preluarea datelor financiare de la serviciile web, prin protocolul HTTP.

Datele sunt livrate celorlalte componente ale aplicației în două forme simple:
- cotații: listă de dicționare cu cheile simbol, denumire, pret și pret_anterior;
- serie istorică: listă de dicționare cu cheile data (AAAA-LL-ZZ) și pret, ordonată cronologic.
"""

import datetime
import time
import xml.etree.ElementTree as ET

import requests

from aplicatie_financiara import configurare

# Adresele serviciilor web interogate
URL_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/"
URL_COINGECKO = "https://api.coingecko.com/api/v3/"
URL_BNR = "https://curs.bnr.ro/"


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
            if categorie == "valute":
                return self._cotatii_valute()
            return self._cotatii_cripto()
        except requests.RequestException as eroare:
            # Fără conexiune sau cu o cerere refuzată, fereastra va folosi datele salvate local
            titlu = configurare.CATEGORII[categorie]
            raise EroareDescarcare(f"{titlu}: datele nu au putut fi descărcate", str(eroare))

    def descarca_istoric(self, categorie, simbol):
        """Întoarce seria istorică de prețuri zilnice a unui element."""
        try:
            if categorie == "actiuni":
                return self._serie_yahoo(simbol, "2y")
            if categorie == "valute":
                return self._istoric_valuta(simbol)
            return self._istoric_cripto(simbol)
        except requests.RequestException as eroare:
            raise EroareDescarcare(f"{simbol}: datele nu au putut fi descărcate", str(eroare))

    # ----- Acțiuni: Yahoo Finance (răspuns JSON) -----

    def _cotatii_actiuni(self):
        """Citește pentru fiecare acțiune ultimele două prețuri de închidere."""
        cotatii = []
        for simbol in configurare.ELEMENTE["actiuni"]:
            serie = self._serie_yahoo(simbol, "5d")
            pret = serie[-1]["pret"]
            pret_anterior = serie[-2]["pret"]
            cotatii.append(self._cotatie("actiuni", simbol, pret, pret_anterior))
        return cotatii

    def _serie_yahoo(self, simbol, perioada):
        """Descarcă prețurile zilnice de închidere ale unei acțiuni."""
        raspuns = self._cere(URL_YAHOO + simbol, {"range": perioada, "interval": "1d"})
        rezultat = raspuns.json()["chart"]["result"][0]
        momente = rezultat["timestamp"]
        preturi = rezultat["indicators"]["quote"][0]["close"]
        valori = {}
        for pozitie in range(len(momente)):
            pret = preturi[pozitie]
            # În zilele fără tranzacții, prețul lipsește din răspuns
            if pret is not None:
                data = data_din_secunde(momente[pozitie])
                valori[data] = pret
        return construieste_serie(valori)

    # ----- Cursuri valutare: Banca Națională a României (răspuns XML) -----

    def _cotatii_valute(self):
        """Citește cursurile BNR din ultimele două zile bancare."""
        raspuns = self._cere(URL_BNR + "nbrfxrates10days.xml")
        cursuri = self._citeste_xml_bnr(raspuns.content)
        zile = sorted(cursuri)
        cursuri_curente = cursuri[zile[-1]]
        cursuri_anterioare = cursuri[zile[-2]]
        cotatii = []
        for simbol in configurare.ELEMENTE["valute"]:
            pret = cursuri_curente[simbol]
            pret_anterior = cursuri_anterioare[simbol]
            cotatii.append(self._cotatie("valute", simbol, pret, pret_anterior))
        return cotatii

    def _istoric_valuta(self, simbol):
        """Descarcă pentru o valută cursurile BNR din anul trecut și din anul curent."""
        an_curent = datetime.date.today().year
        valori = {}
        for an in [an_curent - 1, an_curent]:
            raspuns = self._cere(f"{URL_BNR}files/xml/years/nbrfxrates{an}.xml")
            cursuri = self._citeste_xml_bnr(raspuns.content)
            for data in cursuri:
                valori[data] = cursuri[data][simbol]
        return construieste_serie(valori)

    def _citeste_xml_bnr(self, continut_xml):
        """Extrage cursurile dintr-un document XML al BNR, sub forma {data: {valuta: curs}}."""
        cursuri = {}
        radacina = ET.fromstring(continut_xml)
        for nod in radacina.iter():
            # Fiecare nod „Cube” conține cursurile valutare publicate într-o zi
            if nod.tag.endswith("Cube"):
                cursuri_zi = {}
                for rata in nod:
                    curs = float(rata.text)
                    # Unele cursuri sunt publicate pentru 100 de unități (de exemplu, HUF)
                    multiplicator = rata.get("multiplier")
                    if multiplicator is not None:
                        curs = curs / int(multiplicator)
                    cursuri_zi[rata.get("currency")] = curs
                cursuri[nod.get("date")] = cursuri_zi
        return cursuri

    # ----- Criptomonede: CoinGecko (răspuns JSON) -----

    def _cotatii_cripto(self):
        """Citește prețul curent al criptomonedelor și prețul lor de acum 24 de ore."""
        identificatori = ",".join(configurare.ID_COINGECKO.values())
        parametri = {"vs_currency": "usd", "ids": identificatori}
        raspuns = self._cere(URL_COINGECKO + "coins/markets", parametri)

        monede = {}
        for moneda in raspuns.json():
            monede[moneda["id"]] = moneda

        cotatii = []
        for simbol in configurare.ELEMENTE["cripto"]:
            moneda = monede[configurare.ID_COINGECKO[simbol]]
            pret = moneda["current_price"]
            pret_anterior = pret - moneda["price_change_24h"]
            cotatii.append(self._cotatie("cripto", simbol, pret, pret_anterior))
        return cotatii

    def _istoric_cripto(self, simbol):
        """Descarcă prețurile zilnice ale unei criptomonede din ultimul an."""
        identificator = configurare.ID_COINGECKO[simbol]
        parametri = {"vs_currency": "usd", "days": 365, "interval": "daily"}
        raspuns = self._cere(f"{URL_COINGECKO}coins/{identificator}/market_chart", parametri)
        valori = {}
        for punct in raspuns.json()["prices"]:
            # Fiecare punct are forma [moment în milisecunde, preț]
            data = data_din_secunde(punct[0] / 1000)
            valori[data] = punct[1]
        return construieste_serie(valori)

    # ----- Metode ajutătoare -----

    def _cere(self, adresa, parametri=None):
        """Trimite o cerere HTTP de tip GET și întoarce răspunsul serverului."""
        raspuns = requests.get(
            adresa, params=parametri, headers=self.antete, timeout=self.timp_asteptare
        )
        # Un cod de eroare primit de la server este transformat în excepție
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
