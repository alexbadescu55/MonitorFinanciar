# Monitor Financiar

Monitor Financiar este o aplicație desktop scrisă în Python pentru urmărirea cotațiilor acțiunilor,
cursurilor valutare și prețurilor criptomonedelor, împreună cu grafice, indicatori și predicții.

## Instalare și rulare

```bash
./porneste.sh
```

## Structură planificată

- `aplicatie_financiara/achizitie_date/` – descărcarea datelor web și stocarea locală
- `aplicatie_financiara/procesare_predictie/` – calculul indicatorilor și predicțiile pieței
- `aplicatie_financiara/interfata_grafica/` – interfața desktop Tkinter și graficele matplotlib
