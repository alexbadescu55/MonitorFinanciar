"""Setările aplicației: elementele urmărite, fișierele locale și parametrii de lucru."""

import os

# Categoriile de elemente: cheia internă implementării -> titlul afișat în interfață
CATEGORII = {
    "actiuni": "Acțiuni",
    "valute": "Cursuri valutare",
    "cripto": "Criptomonede",
}

# Elementele urmărite în fiecare categorie: simbol -> denumire
ELEMENTE = {
    "actiuni": {
        "AAPL": "Apple",
        "MSFT": "Microsoft",
        "GOOGL": "Alphabet (Google)",
        "AMZN": "Amazon",
        "NVDA": "NVIDIA",
        "META": "Meta Platforms",
        "TSLA": "Tesla",
        "NFLX": "Netflix",
    },
    "valute": {
        "EUR": "Euro",
        "USD": "Dolar american",
        "GBP": "Liră sterlină",
        "CHF": "Franc elvețian",
        "CAD": "Dolar canadian",
        "PLN": "Zlot polonez",
        "HUF": "Forint maghiar",
        "MDL": "Leu moldovenesc",
        "XAU": "Aur (un gram)",
    },
    "cripto": {
        "BTC": "Bitcoin",
        "ETH": "Ethereum",
        "SOL": "Solana",
        "XRP": "XRP",
        "BNB": "BNB",
        "ADA": "Cardano",
        "DOGE": "Dogecoin",
        "LTC": "Litecoin",
    },
}

# Identificatorii folosiți de serviciul CoinGecko pentru criptomonede
ID_COINGECKO = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "XRP": "ripple",
    "BNB": "binancecoin",
    "ADA": "cardano",
    "DOGE": "dogecoin",
    "LTC": "litecoin",
}

# Unitatea în care sunt exprimate prețurile din fiecare categorie
UNITATI = {"actiuni": "Preț (USD)", "valute": "Curs (RON)", "cripto": "Preț (USD)"}

# Categoriile ale căror prețuri sunt în dolari și pot fi transformate în lei
CATEGORII_IN_DOLARI = ["actiuni", "cripto"]

# Perioadele de analiză: denumirea afișată -> numărul de zile calendaristice
PERIOADE = {
    "1 lună": 30,
    "3 luni": 91,
    "6 luni": 182,
    "1 an": 365,
    "Tot istoricul": 36500,  # o sută de ani: acoperă orice istoric
}
PERIOADA_IMPLICITA = "6 luni"

# Numărul de zile pe care se calculează cele două medii mobile
FEREASTRA_SCURTA = 20
FEREASTRA_LUNGA = 50

# Orizonturile de predicție disponibile, în zile de tranzacționare
ORIZONTURI = [7, 14, 30, 60, 90]
ORIZONT_IMPLICIT = 30

# Directoarele și fișierele locale în care sunt păstrate datele
DIRECTOR_PROIECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRECTOR_DATE = os.path.join(DIRECTOR_PROIECT, "date")
DIRECTOR_ISTORIC = os.path.join(DIRECTOR_DATE, "istoric")
DIRECTOR_EXEMPLE = os.path.join(DIRECTOR_DATE, "exemple")
FISIER_JURNAL = os.path.join(DIRECTOR_DATE, "jurnal.txt")

# Cotațiile sunt actualizate automat la fiecare 5 minute (în milisecunde)
INTERVAL_ACTUALIZARE = 5 * 60 * 1000

# Numărul maxim de rânduri păstrate în jurnalul de activitate
LINII_JURNAL = 500
