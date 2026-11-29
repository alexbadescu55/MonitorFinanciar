# Răspunsuri reale ale serviciilor web

Fișierele din acest director sunt răspunsuri reale ale celor trei servicii web, cu cererile pe care le face aplicația. Ele arată din ce documente își extrage aplicația datele. Aplicația nu salvează aceste răspunsuri: le citește în memorie și păstrează doar valorile de care are nevoie (în `date/istoric`).

## 1. Acțiuni: `yahoo_actiune_AAPL.json`

Cererea: `https://query1.finance.yahoo.com/v8/finance/chart/AAPL?range=5d&interval=1d`,
făcută de `_serie_yahoo`. Pentru cotații, aplicația cere ultimele 5 zile (`range=5d`), iar
pentru istoric ultimii 2 ani (`range=2y`).

Ce extrage aplicația:

- `chart` → `result[0]` → `timestamp`: momentele zilelor de tranzacționare.
- `chart` → `result[0]` → `indicators` → `quote[0]` → `close`: prețurile de închidere.
- Restul (`meta`, `open`, `high`, `low`, `volume`) nu este folosit.

Rezultatul pentru acest fișier este o serie de 5 valori, de la 20.11.2026 (342,56 dolari)
la 27.11.2026 (358,54 dolari).

## 2. Cursuri valutare: `bnr_cursuri_10_zile.xml`

Cererea: `https://curs.bnr.ro/nbrfxrates10days.xml`, făcută de `_cotatii_valute`. Pentru
istoric, `_istoric_valuta` cere fișierele anuale
`https://curs.bnr.ro/files/xml/years/nbrfxrates2025.xml` și `nbrfxrates2026.xml`, care au
aceeași structură, cu câte un `Cube` pentru fiecare zi bancară.

Structura documentului:

- `DataSet` conține `Header` (cine publică și data publicării) și `Body`;
- în `Body` este câte un element `Cube` pentru fiecare zi, cu data în atributul `date`
  (aici 10 zile, de la 16.11 la 27.11.2026);
- într-un `Cube` este câte un element `Rate` pentru fiecare valută (aici 37): atributul
  `currency` este simbolul, iar textul este cursul în lei. Unele valute au și atributul
  `multiplier="100"`: cursul este pentru 100 de unități.

Ce extrage aplicația: `_citeste_xml_bnr` face din fiecare `Cube` un dicționar
{valută: curs} și împarte la 100 cursurile date pentru 100 de unități (HUF: 1.4442 devine
0,014442). `_cotatii_valute` ia ultimele două zile (27.11 și 26.11) și doar cele 9
valute din `configurare.py`. De exemplu, la euro: `pret` = 5,3434 și `pret_anterior` = 5,3431.

## 3. Criptomonede, cotații: `coingecko_cotatii.json`

Cererea: `https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=bitcoin,ethereum,…`
(cu toate cele 8 monede din `configurare.py`), făcută de `_cotatii_cripto`. Răspunsul este o
listă cu câte un dicționar de 26 de câmpuri pentru fiecare monedă.

Ce extrage aplicația, din fiecare dicționar:

- `id` (de exemplu `"bitcoin"`): după el este găsită moneda, prin dicționarul
  `ID_COINGECKO` din `configurare.py`;
- `current_price`: prețul curent, care devine `pret`;
- `price_change_24h`: cât s-a schimbat prețul în ultimele 24 de ore. Din el se calculează
  `pret_anterior` = `current_price` − `price_change_24h`, adică prețul de acum 24 de ore.
  La Bitcoin: 59877 − 395,79 = 59481,21.

Celelalte câmpuri nu sunt folosite. Denumirea afișată vine din `configurare.py`,
nu din câmpul `name`.

## 4. Criptomonede, istoric: `coingecko_istoric_BTC.json`

Cererea: `https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=365&interval=daily`,
făcută de `_istoric_cripto`.

Structura: trei liste, `prices`, `market_caps` și `total_volumes`, de perechi
[moment în milisecunde, valoare]. Aplicația folosește doar `prices`.

Ce extrage aplicația: din fiecare pereche, data și prețul. CoinGecko dă câte un punct pentru ora 00:00 a fiecărei zile și încă unul pentru momentul cererii. Pentru ziua cererii rămâne valoarea
din urmă, pentru că dicționarul `valori` păstrează, pentru fiecare dată, ultima valoare
scrisă. Astfel, cele 366 de puncte din acest fișier devin 365 de valori, de la 30.11.2025 la
29.11.2026.
