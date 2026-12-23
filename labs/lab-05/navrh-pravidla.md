# Návrh custom detection rule

Zkopíruj si soubor třeba jako `muj-navrh.md` a vyplň prázdná pole. Do sloupce „Proč“ napiš důvod opřený o data. Pořadí odpovídá průvodci v portálu.

## Pravidlo A: Office spustil příkazový řádek nebo PowerShell

### 1. Kontrola dotazu

| Otázka | Odpověď |
|---|---|
| Vrací `Timestamp`? | |
| Vrací `DeviceId` a (v portálu) `ReportId`? | |
| Který sloupec určí impacted asset? | |
| Kolik řádků vrátí za čtyři dny? Vejde se do 150 alertů na běh? | |

### 2. General a Alert settings

| Pole | Tvoje volba | Proč |
|---|---|---|
| Detection name | | |
| Frequency | | |
| Lookback, který z ní plyne | | |
| Alert title (nejvýš 3 sloupce `{{...}}`) | | |
| Severity | | |
| Tactic (jedna) | | |
| Techniques / Sub-techniques | | |
| Recommended actions | | |

| Custom detail (Key) | Sloupec (Parameter) |
|---|---|
| | |

### 3. Entity mapping

| Skupina | Entita | Sloupec z dotazu |
|---|---|---|
| Impacted Assets | | |
| Impacted Assets | | |
| Related Evidence | | |

### 4. Incident settings a Scope

| Pole | Tvoje volba | Proč |
|---|---|---|
| Alert grouping (výchozí Disabled) | | |
| Scope | | |

### 5. Automated actions

| Akce | Ano / ne / později | Co by na našich datech udělala |
|---|---|---|
| Collect investigation package | | |
| Isolate device | | |
| Quarantine file | | |
| Mark user as compromised | | |

## Pravidlo B: opakovaná neúspěšná přihlášení

| Pole | Tvoje volba | Proč |
|---|---|---|
| Práh v dotazu | | |
| Frequency a lookback | | |
| Alert title | | |
| Severity | | |
| Tactic, Technique | | |
| Impacted Assets | | |
| Related Evidence | | |
| Custom details | | |

| Akce | Ano / ne / později | Co by na našich datech udělala |
|---|---|---|
| Isolate device | | |
| Disable user | | |

## Pravidlo C: průzkumné nástroje

| Pole | Tvoje volba | Proč |
|---|---|---|
| Frequency a lookback | | |
| Tactic, Techniques | | |
| Impacted Assets | | |
| Automated actions | | |

## Před zapnutím

| Otázka | Odpověď |
|---|---|
| Co se stane hned po **Create**? | |
| Kdy a podle čeho zapneš automatické akce? | |
| Jak poznáš, že pravidlo běží v pořádku? | |
