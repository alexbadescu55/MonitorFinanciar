"""Funcții care transformă numerele și datele în texte potrivite pentru afișare."""

import datetime
import math


def text_numar(valoare, zecimale):
    """Scrie un număr în format românesc: punct la mii și virgulă la zecimale."""
    text = format(valoare, f",.{zecimale}f")
    # Separatorii formatului englezesc (1,234.56) sunt interschimbați
    return text.replace(",", " ").replace(".", ",").replace(" ", ".")


def zecimale_pret(valoare):
    """Alege numărul de zecimale potrivit mărimii unui preț."""
    if valoare >= 10:
        return 2
    if valoare >= 0.1:
        return 4
    return 6


def text_pret(valoare):
    """Formatează un preț; cu cât este mai mic, cu atât are mai multe zecimale."""
    if math.isnan(valoare):
        return "–"
    return text_numar(valoare, zecimale_pret(valoare))


def text_procent(valoare):
    """Formatează un procent cu două zecimale (de exemplu 1,25%)."""
    return text_numar(valoare, 2) + "%"


def text_variatie(valoare):
    """Formatează o variație procentuală, cu semn (de exemplu +1,25%)."""
    # Semnul se alege după rotunjire, ca să nu apară +0,00% sau -0,00%
    valoare = round(valoare, 2)
    if valoare > 0:
        return "+" + text_procent(valoare)
    if valoare == 0:
        # round(-0.003, 2) dă -0.0, care altfel ar fi scris „-0,00%”
        return text_procent(0)
    return text_procent(valoare)


def text_ecuatie(ecuatie):
    """Rescrie ecuația primită de la SymPy cu virgulă zecimală și semnul · la înmulțire."""
    return ecuatie.replace(".", ",").replace("*", " · ")


def text_data(data):
    """Transformă o dată din forma AAAA-LL-ZZ în forma ZZ.LL.AAAA."""
    return datetime.date.fromisoformat(data).strftime("%d.%m.%Y")


def text_zile(numar):
    """Scrie un număr de zile după regulile limbii române (7 zile, dar 30 de zile)."""
    if numar == 1:
        return "o zi"
    ultimele_doua_cifre = numar % 100
    if numar >= 20 and (ultimele_doua_cifre == 0 or ultimele_doua_cifre >= 20):
        return f"{numar} de zile"
    return f"{numar} zile"
