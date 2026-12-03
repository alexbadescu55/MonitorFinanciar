# Monitor Financiar

**Link GitHub:** https://github.com/alexbadescu55/MonitorFinanciar.git

**Autor:** Bădescu-Singureanu D.S. Alexandru-Eduard (proiect realizat individual)

Monitor Financiar este o aplicație scrisă în Python care urmărește cotațiile acțiunilor, cursurile
valutare și prețurile criptomonedelor. Datele sunt descărcate de la servicii web publice, salvate
local și afișate sub formă de tabele, împreună cu grafice, indicatori financiari și predicții ale
pieței.

## Funcționalitățile principale

- Afișarea cotațiilor curente pentru acțiunile a opt companii recunoscute la nivel mondial
  (informații preluate de la Yahoo Finance), nouă cursuri valutare față de leu (Banca Națională a
  României) și prețurile a opt criptomonede (CoinGecko). Toate datele sunt actualizate
  automat la fiecare cinci minute.
- Generarea de grafice privind evoluția pieței pentru perioade variabile (una, trei, șase,
  douăsprezece luni sau tot istoricul).
- Afișarea indicatorilor pentru perioada selectată: variația, minimul, maximul, media, randamentul
  zilnic mediu, volatilitatea zilnică și anuală, echivalentul în lei al prețurilor și
  tendința mediilor mobile.
- Generarea de predicții ale pieței prin trei metode: numerică (NumPy), simbolică (SymPy)
  și prin simulare (SimPy).
- Păstrarea unui istoric local al datelor descărcate, pentru afișarea lor chiar și în
  lipsa conexiunii la internet.
- Importul și exportul datelor din/în fișiere CSV și JSON.
- Salvarea evenimentelor și a erorilor într-un fișier jurnal (log file), afișat
  într-o fereastră separată.

## Limbaje și tehnologii folosite

- `Python 3` (limbajul de programare în care este scrisă aplicația)
- `Tkinter` (interfața grafică)
- `requests` (cererile HTTP)
- `pandas` și `NumPy` (calculul indicatorilor)
- `SymPy` și `SimPy` (simularea și predicțiile pieței)
- `matplotlib` (graficul)
- modulele standard `json`, `csv` și `xml.etree.ElementTree` (fișierele locale și datele primite)
- `concurrent.futures` (rularea în fundal)
- `Bash` și `virtualenv` (scriptul de pornire și mediul virtual)
- `Git` (versionarea codului).

## Instalare și rulare

Pentru a rula aplicația, este necesară rularea scriptului `porneste.sh`, care creează un mediu
virtual Python, instalează bibliotecile necesare și pornește aplicația:

```bash
./porneste.sh
```

## Utilizare

1. Selectarea unui rând din tabel afișează graficul și indicatorii elementului selectat.
   Tab-urile „Acțiuni”, „Cursuri valutare” și „Criptomonede” schimbă categoria datelor afișate.

2. Cu ajutorul listei „Perioadă”, se alege intervalul analizat, iar caseta „Medii mobile” afișează
   sau ascunde mediile mobile.

3. Prin apăsarea butonului „Generează predicții”, se calculează estimările pentru orizontul ales,
   între 7 și 90 de zile de tranzacționare. Orizontul nu poate depăși
   numărul de valori din perioadă.

4. Butonul „Actualizează datele” descarcă ultimele cotații și completează istoricul
   local al elementului afișat.

5. Butoanele „Importă date dintr-un fișier” și „Exportă datele” gestionează fișierele CSV și JSON
   pentru încărcarea și salvarea datelor financiare.

6. Butonul „Jurnal” deschide o fereastră care arată evenimentele și erorile
   înregistrate de aplicație.

## Datele salvate local

Datele descărcate sunt păstrate în directorul `date/istoric`, creat la prima rulare:

- `cotatii_<categorie>.json` – ultimele cotații ale unei categorii;
- `istoric_<categorie>_<simbol>.csv` – istoricul unui element, completat la fiecare descărcare.

Fără internet, aplicația afișează informațiile din aceste fișiere și arată data la care au fost
salvate. Evenimentele și erorile sunt scrise în fișierul `date/jurnal.txt`.

## Formatul fișierelor pentru import și export

O serie de date specifică unui element financiar este un șir de înregistrări care conțin
câmpurile `data` (în formatul `AAAA-LL-ZZ`) și `pret` (număr real).
Înregistrările sunt ordonate cronologic, de la cea mai veche până la cea mai recentă.

Fișierele CSV și JSON pentru import și export au următoarea structură:

```text
data,pret
2026-01-05,5.0905
2026-01-08,5.0871
```

```json
[
    {"data": "2026-01-05", "pret": 5.0905},
    {"data": "2026-01-08", "pret": 5.0871}
]
```

Utilizatorul poate alege formatul fișierului pentru import sau export.

## Metodele de predicție ale pieței

Toate estimările pornesc de la ultima valoare cunoscută.

- **Trend recent amortizat (NumPy)** – continuă în viitor media ponderată a variațiilor
  zilnice, în care cele recente contează mai mult, cu pași tot mai mici.
- **Trend liniar (SymPy)** – determină simbolic, prin metoda celor mai mici pătrate,
  dreapta care aproximează cel mai bine prețurile, apoi rezolvă ecuația ei pentru a afla
  în câte zile prețul s-ar modifica cu 5%.
- **Simulare (SimPy)** – rulează 1000 de scenarii, fiecare cu două procese: unul
  modifică zilnic prețul cu o variație aleatoare, celălalt produce, la intervale
  aleatoare, șocuri alese dintre cele mai mari variații ale perioadei. Sunt afișate
  scenariul median și intervalul în care se află 90% dintre scenarii.

## Arhitectura

```text
main.py                     punctul de pornire al aplicației
porneste.sh                 pregătește mediul virtual și pornește aplicația
aplicatie_financiara/       pachetul rădăcină
├── configurare.py          elementele financiare urmărite, fișierele locale, parametrii
├── achizitie_date/         componenta de achiziție și stocare a datelor
│   ├── api_client.py       descărcarea datelor prin HTTP
│   └── stocare.py          fișierele locale, importul, exportul, jurnalul
├── procesare_predictie/    componenta de procesare și predicție
│   ├── procesare.py        combinarea datelor, medii mobile, indicatori
│   └── predictor.py        cele trei metode de predicție
└── interfata_grafica/      componenta de interfață grafică
    ├── interfata.py        fereastra principală și fereastra jurnalului
    ├── panouri.py          tabelul de cotații, indicatorii, predicțiile
    ├── grafice.py          graficul matplotlib
    ├── formatare.py        afișarea valorilor numerice
    └── stil.py             culorile, fonturile și stilul ferestrelor
date/exemple/               exemple de fișiere pentru import
```

Componentele aplicației sunt independente, comunicând între ele prin liste și dicționare
care conțin datele necesare.

## Programarea asincronă

Descărcarea datelor și calculul predicțiilor rulează în fire de execuție separate, prin
`ThreadPoolExecutor.submit` din modulul `concurrent.futures`, pentru
executarea asincronă a funcțiilor.

## Testare și depanare

Aplicația a fost testată manual în mai multe scenarii, pentru a verifica
funcționalitatea și comportamentul:

1. Pornire cu internet: tabelele se completează cu date și graficele sunt generate.
2. Alegerea elementelor din fiecare categorie și schimbarea perioadei.
3. Generarea predicțiilor pe mai multe orizonturi.
4. Pornire fără internet, după o rulare reușită: apar datele salvate local.
5. Pornire fără internet, după ștergerea directorului `date/istoric`: în locul datelor
   apar mesaje de eroare.
6. Importul fișierelor din `date/exemple` și exportul diferitelor serii de date
   în formatele disponibile.

Fereastra „Jurnal” (fișierul `date/jurnal.txt`) a fost folosită pentru aceste scenarii, înregistrând
evenimentele și erorile apărute.

## Dificultăți întâmpinate și soluții

- **Blocarea interfeței.** Descărcarea datelor și calculul predicțiilor durează câteva secunde,
  timp în care interfața este inactivă. Pentru a preveni această problemă, ele rulează în fundal,
  folosind un fir de execuție separat.
- **Trei servicii cu formate diferite.** Yahoo Finance trimite răspunsurile în format JSON, cu
  momentele de timp exprimate în secunde, BNR folosește formatul XML, cu unele cursuri valutare
  publicate pentru 100 de unități, iar CoinGecko trimite răspunsurile în format JSON, cu momentele
  istoricului exprimate în milisecunde. Pentru fiecare serviciu folosit, am definit câte o metodă
  care aduce datele la aceeași formă, o listă de înregistrări având câmpurile `data` și `pret`.
- **Lipsa conexiunii la internet.** Datele descărcate sunt salvate local, iar când descărcarea nu
  reușește, aplicația afișează informațiile salvate, împreună cu data salvării.
- **Variații foarte mici afișate greșit.** O variație de -0,003% apărea ca o scădere importantă în
  interfața aplicației. Pentru a preveni această problemă, variațiile sunt rotunjite la două
  zecimale înainte de alegerea semnului, a săgeții și a culorii de afișare.
- **Dezvoltarea interfeței grafice.** Interfața grafică reprezintă peste jumătate din codul
  aplicației: fereastra principală conține tab-urile cu tabele, graficul, indicatorii, predicțiile
  și butoanele, care trebuie să încapă pe ecran și să funcționeze împreună. Pentru a o dezvolta, am
  împărțit-o în mai multe module și am stabilit o dimensiune minimă a ferestrei principale, astfel
  încât să fie vizibile toate widget-urile.

## Dezvoltare individuală

Proiectul a fost realizat individual de Bădescu-Singureanu D.S. Alexandru-Eduard,
respectând documentația arhitecturală. Proiectul a fost făcut public pe GitHub la
3 decembrie 2026, respectând termenul-limită de finalizare.
