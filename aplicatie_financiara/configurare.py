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

# Directoarele și fișierele locale în care sunt păstrate datele
DIRECTOR_PROIECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRECTOR_DATE = os.path.join(DIRECTOR_PROIECT, "date")
DIRECTOR_ISTORIC = os.path.join(DIRECTOR_DATE, "istoric")
DIRECTOR_EXEMPLE = os.path.join(DIRECTOR_DATE, "exemple")
FISIER_JURNAL = os.path.join(DIRECTOR_DATE, "jurnal.txt")

# Numărul maxim de rânduri păstrate în jurnalul de activitate
LINII_JURNAL = 500
