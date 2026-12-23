# Návrh analytického pravidla: vzorové řešení

Dotazy s výsledky jsou v [reseni.kql.md](reseni.kql.md). Jiná volba může být také správná, důležitý je důvod.

## Pravidlo A: password spray (SigninLogs)

### 1. Obecné údaje

| Pole | Volba | Proč |
|---|---|---|
| Name | Password spray z jedné IP adresy | Název říká, co se stalo. |
| Description | Z jedné adresy přišly během hodiny neúspěšné pokusy o přihlášení k 10 a více účtům. Ověř účty ve sloupci `UspesneUcty`. | Analytik hned ví, kde začít. |
| Severity | Medium | Samotné pokusy mají omezený dopad. Po úspěchu závažnost zvedne sloupec `Zavaznost`. |
| MITRE ATT&CK: taktika | Credential Access | Útočník chce získat platné heslo. |
| MITRE ATT&CK: technika | T1110 Brute Force | Bez techniky by pravidlo v matici chybělo. Přesnější podtechniku si najdi na attack.mitre.org. |

### 2. Dotaz

Úkol 4 v [reseni.kql.md](reseni.kql.md), s `where TimeGenerated >= ago(1h)` místo `between`.

| Otázka | Odpověď |
|---|---|
| Které kódy `ResultType` počítáš a které ne? | Počítám `50126`, `50034` a z dotazu Microsoftu `50053`, `50055`, `50057`. Vynechávám `50074`, protože nejde o špatné heslo. |
| Vrací dotaz sloupec `TimeGenerated`? | Ano, jako `max(TimeGenerated)`. |
| Co znamená jeden řádek výsledku? | Jednu adresu, která překročila práh. |

### 3. Ladění prahu

| Měření | Hodnota |
|---|---|
| Nejvíc různých účtů z jedné běžné adresy za hodinu | 1 |
| Různé účty z útočné adresy za hodinu | 22 |
| Nejvíc různých účtů z útočné adresy za 5 minut | 6 |
| Můj práh v dotazu | 10 a více účtů za hodinu |

Čtyři dny malé firmy jsou krátký vzorek. V ostrém provozu práh ověř na delší historii a na **Results simulation**.

### 4. Plán a práh

| Pole | Volba | Proč |
|---|---|---|
| Run query every | 15 minut | Útok zachytí běh 02:30 místo 03:00. |
| Lookup data from the last | 1 hodina | Útok trval 43 minut, do okna se vejde celý. Interval je kratší než lookback, díra nevznikne. |
| Alert threshold | Větší než 0 | Práh už řeší dotaz. Tady se počítají řádky, ne pokusy. |
| Event grouping | Trigger an alert for each event | Řádek je adresa, každá tak dostane vlastní alert a vlastní závažnost. |
| Stop running query after alert is generated | Vypnuto | Odmlka by schovala i spray z jiné adresy. Duplicity řeší seskupení. |

### 5. Obohacení alertu

| Entita | Identifikátor | Sloupec z dotazu |
|---|---|---|
| IP | Address | `IPAddress` |

Účty nemapujeme: řádek shrnuje celou adresu a účty v něm jsou seznam. Patří do custom details. Kdyby se navíc entita účtu mezi běhy měnila, seskupení podle shody všech entit by útok roztrhlo do více incidentů.

| Custom detail (Key) | Sloupec (Value) |
|---|---|
| Pokusu | `Pokusu` |
| Uctu | `Uctu` |
| UspesneUcty | `UspesneUcty` |

| Alert details | Volba |
|---|---|
| Alert Name Format | `Password spray z {{IPAddress}}: {{Uctu}} účtů` |
| AlertSeverity ze sloupce | `Zavaznost` (hodnoty Medium a High jsou povolené) |

V Defender portal pojmenovává incidenty korelační engine, takže vlastní název alertu se v názvu incidentu nemusí objevit.

### 6. Incidenty

| Pole | Volba | Proč |
|---|---|---|
| Vytváření incidentů | Enabled | Musí zůstat zapnuté i po připojení k Defender portal. |
| Alert grouping | Enabled | Jinak by šest alertů znamenalo šest incidentů. |
| Časové okno seskupení | 5 hodin (výchozí) | Alerty jednoho útoku vznikly během 75 minut. |
| Kritérium seskupení | Shoda všech entit | Jediná entita je IP adresa, a ta je ve všech alertech stejná. |

V Defender portal platí toto seskupení jen při vzniku incidentu, dál rozhoduje korelační engine Defender XDR.

### 7. Ověření

| Otázka | Odpověď |
|---|---|
| Kolik alertů by útok vyvolal? | 6 (běhy 02:30 až 03:45) |
| Kolik incidentů z nich vznikne? | 1, díky seskupení podle IP adresy |
| Který běh by útok zachytil jako první? | 02:30, se zpožděním v 02:35 |
| Jaký spray by pravidlo přehlédlo? | Pomalý (méně než 10 účtů za hodinu) a rozložený na mnoho adres |

Na pomalý spray se hodí druhé pravidlo s delším lookbackem, nejvýš 14 dní, a s vlastním prahem.

## Pravidlo B: neúspěšná přihlášení k Windows (SecurityEvent)

| Pole | Volba | Proč |
|---|---|---|
| Je v datech password spray? | Ne | Z každé adresy jde za hodinu jen o jeden účet. |
| Co pravidlo hledá | Mnoho pokusů z jedné adresy na jeden účet | 16 událostí 4625 na `svc-zaloha`, ostatní účty mají po jedné. |
| Práh v dotazu | 10 a více pokusů za hodinu | Mezi běžnou 1 a útočnými 16. |
| Run query every / Lookup data from the last | 15 minut / 1 hodina | První zásah v 10:00, úspěšné přihlášení přišlo v 10:12:09. |
| Entity | Account: Name = `TargetUserName`, NTDomain = `Domena`; IP: Address = `IpAddress`; Host: HostName = `Computer` | Řádek popisuje jeden účet, jednu adresu a jeden server, lze tedy mapovat vše. Samotné jméno bez domény je slabý identifikátor. |
| Alert grouping | Enabled, 5 hodin, shoda všech entit | Čtyři alerty (10:00 až 10:45) mají stejné entity, vznikne jeden incident. |

Threshold, event grouping, odmlka a technika T1110 jsou stejné jako u pravidla A. Dotaz najdeš v úkolu 6 v [reseni.kql.md](reseni.kql.md).

Podklady kurzu jmenují identifikátory Name, NTDomain a UPN. Názvy Address a HostName si potvrď v nabídce **Identifier** v průvodci.
