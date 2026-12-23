# Návrh analytického pravidla

Vyplň každé prázdné pole. Do sloupce „Proč“ napiš důvod opřený o čísla z dat, ne „protože to tak bývá“.

## Pravidlo A: password spray (SigninLogs)

### 1. Obecné údaje

| Pole | Tvoje volba | Proč |
|---|---|---|
| Name | | |
| Description (1–2 věty) | | |
| Severity | | |
| MITRE ATT&CK: taktika | | |
| MITRE ATT&CK: technika | | |

### 2. Dotaz

```text
(sem vlož svůj dotaz)
```

| Otázka | Odpověď |
|---|---|
| Které kódy `ResultType` počítáš a které ne? | |
| Vrací dotaz sloupec `TimeGenerated`? | |
| Co znamená jeden řádek výsledku? | |

### 3. Ladění prahu

| Měření | Hodnota |
|---|---|
| Nejvíc různých účtů z jedné běžné adresy za hodinu | |
| Různé účty z útočné adresy za hodinu | |
| Nejvíc různých účtů z útočné adresy za 5 minut | |
| Můj práh v dotazu | |

### 4. Plán a práh

| Pole | Tvoje volba | Proč |
|---|---|---|
| Run query every | | |
| Lookup data from the last | | |
| Alert threshold | | |
| Event grouping | | |
| Stop running query after alert is generated | | |

### 5. Obohacení alertu

| Entita | Identifikátor | Sloupec z dotazu |
|---|---|---|
| | | |

| Custom detail (Key) | Sloupec (Value) |
|---|---|
| | |
| | |

| Alert details | Tvoje volba |
|---|---|
| Alert Name Format (nejvýš 3 pole `{{...}}`) | |
| AlertSeverity ze sloupce | |

### 6. Incidenty

| Pole | Tvoje volba | Proč |
|---|---|---|
| Vytváření incidentů | | |
| Alert grouping | | |
| Časové okno seskupení | | |
| Kritérium seskupení | | |

### 7. Ověření

| Otázka | Odpověď |
|---|---|
| Kolik alertů by útok vyvolal? | |
| Kolik incidentů z nich vznikne? | |
| Který běh by útok zachytil jako první? | |
| Jaký spray by pravidlo přehlédlo? | |

## Pravidlo B: neúspěšná přihlášení k Windows (SecurityEvent)

| Pole | Tvoje volba | Proč |
|---|---|---|
| Je v datech password spray? | | |
| Co pravidlo hledá | | |
| Práh v dotazu | | |
| Run query every / Lookup data from the last | | |
| Entity (entita, identifikátor, sloupec) | | |
| Alert grouping | | |

```text
(sem vlož svůj dotaz)
```
