# Návrh vrstev a retence

Vyplň každé prázdné pole. Do sloupce „Proč“ napiš důvod opřený o `tabulky.csv`: kdo data potřebuje, jak dlouho a zda nad nimi běží pravidlo.

## 1. Vrstva a retence

- **Vrstva:** `Analytics`, `Lake` (Data Lake tier), nebo `XDR` (XDR default tier).
- **Analytics (dny):** u `Lake` napiš 0, u `XDR` 30.
- **Total (dny):** celková doba uchování, ne přídavek. U `Lake` je to jeho Retention, u `XDR` 30.

| Tabulka | Vrstva | Analytics (dny) | Total (dny) | Proč |
|---|---|---|---|---|
| SigninLogs | | | | |
| SecurityEvent | | | | |
| CommonSecurityLog | | | | |
| Syslog | | | | |
| OfficeActivity | | | | |
| MicrosoftGraphActivityLogs | | | | |
| ThreatIntelIndicators | | | | |
| EmailEvents | | | | |
| DeviceNetworkEvents | | | | |
| DeviceProcessEvents | | | | |

## 2. Objemy v GB

| Veličina | Dnes | Můj návrh |
|---|---|---|
| Ingest do Analytics za 30 dnů | | |
| z toho účtovaný | | |
| Ingest jen do Data Lake za 30 dnů | | |
| Uložení v Analytics nad 90 dnů | | |
| Uložení jen v lake, nekomprimovaně | | |
| Uložení jen v lake, účtovaný objem (6:1) | | |

## 3. Kontrola rizik

| Otázka | Odpověď |
|---|---|
| Které tabulky přepínáš na Data Lake tier a co nad nimi přestane fungovat? | |
| Co by SOC ztratil bez `CommonSecurityLog` v Analytics? (úkol 4) | |
| Který dnešní požadavek firma nesplňuje? | |
| Která data v GB se dají snížit, aniž přijdeš o detekci? | |

## 4. Shrnutí pro vedení

Tři věty bez peněz: co se mění, o kolik GB klesne ingest do Analytics a jaké riziko zůstává.

> (sem napiš shrnutí)
