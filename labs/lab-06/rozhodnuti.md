# Rozhodnutí o alertech

Zkopíruj si soubor třeba jako `moje-rozhodnuti.md`. Do sloupce **Opatření** piš jeden z kódů:

`TUNING` · `SUPPRESSION` · `AUTOMATION` · `PLAYBOOK` · `DOTAZ`

| Skupina | Alert | Čísla z CSV | Šum, duplicita, nebo útok? | Opatření | Důkaz z dat | Co by se pokazilo jinou volbou |
|---|---|---|---|---|---|---|
| A | Password Spray | 1 | | | | |
| B | SSH: mnoho neúspěšných přihlášení | | | | | |
| C | Unwanted software was prevented | | | | | |
| D | Neúspěšné přihlášení k serveru | | | | | |
| E | Suspicious inbox manipulation rule | | | | | |
| F | Spojení na adresu z threat intelligence | | | | | |
| G | Suspicious PowerShell command line, účet `system` | | | | | |
| H | Suspicious PowerShell command line, účet `lucie.horakova` | | | | | |
| I | Connection to a custom network indicator | | | | | |
| J | Mass download by a single user | | | | | |
| K | Email reported by user as not junk | | | | | |
| L | Unfamiliar sign-in properties | | | | | |

## Pravidlo alert tuning pro skupinu G

- **Service source:**
- **Podmínky (a mezi nimi AND, nebo OR?):**
- **Akce (Hide / Resolve / Set as behavior) a proč:**
- **Který alert nesmí pravidlo schovat:**

## Pravidlo alert tuning pro skupinu K

- **Akce a proč ostatní dvě nejdou:**

## Bilance

| | Před | Po |
|---|---|---|
| Alertů celkem | 27 | |
| Z toho pro analytika SOC | 27 | |
