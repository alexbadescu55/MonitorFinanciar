"""Punctul de pornire al aplicației Monitor financiar."""

from aplicatie_financiara.interfata_grafica.interfata import FereastraPrincipala


def main():
    """Creează fereastra principală și pornește bucla de evenimente."""
    fereastra = FereastraPrincipala()
    fereastra.mainloop()


if __name__ == "__main__":
    main()
