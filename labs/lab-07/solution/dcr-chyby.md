# Řešení: 8 chyb v DCR

Opravený soubor je [dcr-opravena.json](dcr-opravena.json).

| # | Kde | Chyba | Oprava |
|---:|---|---|---|
| 1 | XPath 1 | `EventID=4624 and EventID=4625`: jedna událost nemá dvě ID, podmínka nikdy neplatí | `or` |
| 2 | XPath 2 | prázdné `(EventID=)` | výraz smazat |
| 3 | XPath 3 | 22 výrazů v jednom poli, limit DCR je 20 | rozdělit na dvě pole po 11 |
| 4 | XPath 4 | chybí název logu | doplnit `Security!` |
| 5 | XPath 4 | funkce `contains` není podporovaná | přesná shoda s celou cestou |
| 6 | XPath 5 | 4104 nevzniká v logu Security | `Microsoft-Windows-PowerShell/Operational!…` |
| 7 | `dataFlows.streams` | `Microsoft-Syslog`, ale zdroj dodává `Microsoft-SecurityEvent` | `Microsoft-SecurityEvent` |
| 8 | `dataFlows.destinations` | `sentinelWorkspace`, ale cíl se jmenuje `centralWorkspace` | sjednotit jméno |

## Ticho, nebo odmítnutí?

- **Ticho (1, 6):** zápis je v pořádku, jen mu nic neodpovídá. Tyto chyby jsou nejhorší, protože pravidlo vypadá zdravě. Dotaz 2 ukazuje u podmínky s `and` nulu.
- **Neplatný zápis (2, 4, 5) a překročený limit (3):** porušují dokumentovaný tvar, funkce nebo limit.
- **Rozpojený tok (7, 8):** `dataFlows` odkazuje na něco, co v DCR není.

U chyb 2 až 5, 7 a 8 podklady neříkají, jestli je Azure odmítne už při uložení. Nespoléhej na to a po každé změně ověř, že data přibývají.

## Podrobněji

**Chyba 3 a test na vlastním počítači.** `Get-WinEvent` zvládne 23 výrazů, DCR jen 20. Dotaz s 22 výrazy ti tedy lokálně projde, a přesto je pro DCR moc dlouhý. Polí může být v pravidle až 100, rozdělením nic neztratíš.

**Chyba 5 a cena přesné shody.** Opravený řádek najde jen `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`. Stejnou cestu najdeš i v `labs/data/DeviceProcessEvents.csv`. PowerShell spuštěný odjinud pravidlo mine. Když to vadí, sbírej 4688 bez podmínky:

`Security!*[System[(EventID=4688)]]`

Je to také správné řešení, jen přinese víc dat. Aby 4688 vůbec vznikala, musí ji zapnout audit policy.

**Lomítka.** V JSON se zpětné lomítko zdvojuje (`C:\\Windows`). V průvodci píšeš jednoduché.

**Chyba 6 a vzor v dokumentaci.** Oficiální ukázka DCR má v sobě prázdné `(EventID=)` a hledá 4104 v logu Security. Kopírovat ji beze změny nejde. Článek o WEF bere 4104 z `Microsoft-Windows-PowerShell/Operational`. Jak se 4104 rozloží do sloupců `SecurityEvent`, podklady neuvádějí. Po nasazení si to ověř.

## Co v JSON vidět není

DCR sama nic nesbírá. Musí být ke strojům připojená přes **data collection rule association (DCRA)**. Průvodce v portálu asociaci vytvoří a doinstaluje AMA. Když DCR vytváříš přes API, mysli na obojí. Oba servery jsou mimo Azure, takže nejdřív potřebují Azure Arc.

Podklady: `research/docs/09/azure__sentinel__connect-services-windows-based.md`, `research/docs/09/azure__azure-monitor__vm__data-collection-windows-events.md`, článek o WEF ve stejné složce (dodatek F) a `research/docs/10/azure__sentinel__connect-cef-syslog-ama.md` (stream `Microsoft-Syslog`).
