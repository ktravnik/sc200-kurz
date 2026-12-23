# Lab 04: řešení dotazů

Pozor, tady je celé řešení. Všechny časy jsou v UTC. Vyplněný formulář je v [pravidlo.md](pravidlo.md).

## Úkol 1: Kódy výsledků

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Pocet = count() by ResultType, ResultDescription
| sort by Pocet desc
```

Očekávaný výsledek: 4 řádky: `0` (99), `50126` (40), `50034` (12), `50074` (5).

- `0` je úspěch.
- `50126` je špatné jméno nebo heslo. Hlavní stopa.
- `50034` znamená, že účet v adresáři neexistuje. Počítej ho také: útočník střílí i jména jako `admin` nebo `test`.
- `50074` říká, že je vyžadováno silné ověření. O špatné heslo nejde, proto ho vynecháš.

Dotaz Microsoftu z lekce 12 používá `50053`, `50126`, `50055` a `50057`. Tři z nich v datech nejsou, v seznamu je ale necháme. Kód `50034` v něm chybí, a proto by z 22 zkoušených účtů viděl jen 16.

## Úkol 2: Která adresa vyčnívá

```kql
let neuspech = dynamic(["50126", "50034", "50053", "50055", "50057"]);
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType in (neuspech)
| summarize Pokusu = count(), Uctu = dcount(UserPrincipalName) by IPAddress
| sort by Pokusu desc, IPAddress asc
```

Očekávaný výsledek: 7 řádků, první je `203.0.113.77` se 43 pokusy na 22 účtů; ostatní adresy mají 1–2 pokusy na 1–2 účty.

Za celé čtyři dny má každá kancelářská adresa (`192.0.2.10`, `192.0.2.20`) dva pokusy na dva účty. To jsou běžné překlepy. Samotný počet pokusů ale nestačí: 43 pokusů na jeden účet by nebyl spray. Rozhoduje počet **různých účtů**.

## Úkol 3: Okno a práh

### Po hodinách

```kql
let neuspech = dynamic(["50126", "50034", "50053", "50055", "50057"]);
let okno = 1h;
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType in (neuspech)
| summarize Pokusu = count(), Uctu = dcount(UserPrincipalName) by IPAddress, Okno = bin(TimeGenerated, okno)
| sort by Uctu desc, Okno asc
```

Očekávaný výsledek: 9 řádků; první je `203.0.113.77` v okně 2. 11. 02:00 se 43 pokusy na 22 účtů, všech ostatních 8 řádků má `Uctu` = 1.

Mezi běžnou jedničkou a útočnou dvaadvacítkou je velká mezera. Práh **10 účtů** leží uprostřed: snese kancelář, kde se ráno splete několik lidí, a zachytí i poloviční spray. Práh 5 by na těchto datech fungoval také, jen má menší rezervu proti falešným poplachům. Práh 25 by útok přehlédl.

### Po 15 minutách s prahem

```kql
let neuspech = dynamic(["50126", "50034", "50053", "50055", "50057"]);
let okno = 15m;
let prah = 10;
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType in (neuspech)
| summarize Pokusu = count(), Uctu = dcount(UserPrincipalName) by IPAddress, Okno = bin(TimeGenerated, okno)
| where Uctu >= prah
| sort by Okno asc
```

Očekávaný výsledek: 3 řádky pro `203.0.113.77`: 02:15 (16 účtů), 02:30 (11 účtů) a 02:45 (10 účtů).

Práh ještě drží, ale poslední okno prošlo jen těsně. První okno od 02:00 má 6 účtů a vypadlo.

### Po 5 minutách s prahem

```kql
let neuspech = dynamic(["50126", "50034", "50053", "50055", "50057"]);
let okno = 5m;
let prah = 10;
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType in (neuspech)
| summarize Pokusu = count(), Uctu = dcount(UserPrincipalName) by IPAddress, Okno = bin(TimeGenerated, okno)
| where Uctu >= prah
```

Očekávaný výsledek: 0 řádků.

Útočník zkoušel zhruba jeden účet za minutu, do pěti minut se jich vešlo nejvýš 6. Práh a okno proto patří k sobě: když zkrátíš okno, musíš snížit i práh.

## Úkol 4: Dotaz pro pravidlo A

```kql
let neuspech = dynamic(["50126", "50034", "50053", "50055", "50057"]);
let prah = 10;
SigninLogs
| where TimeGenerated between (datetime(2026-11-02T02:00:00Z) .. datetime(2026-11-02T03:00:00Z))
| where ResultType in (neuspech) or ResultType == "0"
| summarize
    TimeGenerated = max(TimeGenerated),
    PrvniPokus = min(TimeGenerated),
    Pokusu = countif(ResultType in (neuspech)),
    Uctu = dcountif(UserPrincipalName, ResultType in (neuspech)),
    Uspesnych = dcountif(UserPrincipalName, ResultType == "0"),
    UspesneUcty = make_set_if(UserPrincipalName, ResultType == "0")
    by IPAddress
| where Uctu >= prah
| extend Zavaznost = iff(Uspesnych > 0, "High", "Medium")
| project TimeGenerated, PrvniPokus, IPAddress, Pokusu, Uctu, Uspesnych, UspesneUcty, Zavaznost
```

Očekávaný výsledek: 1 řádek: `203.0.113.77`, `PrvniPokus` 02:10:02, `TimeGenerated` 02:53:27, `Pokusu` 43, `Uctu` 22, `Uspesnych` 1, `UspesneUcty` `["tomas.kral@zelenakancelar.example"]`, `Zavaznost` High.

- Úspěchy zůstávají v datech až do `summarize`. Díky tomu alert rovnou řekne, čí heslo útočník uhodl.
- `TimeGenerated = max(TimeGenerated)` vrací sloupec, který pravidlo vyžaduje.
- Jeden řádek znamená jednu adresu, tedy jeden alert.
- Slabina: kdyby spray šel z adresy sdílené s kolegy, objeví se v `UspesneUcty` i jejich běžná přihlášení. Úspěch je důvod k prověření, ne důkaz.

V ostrém pravidle nahraď řádek s `between` za `where TimeGenerated >= ago(1h)`.

## Úkol 5: Simulace běhů

```kql
let neuspech = dynamic(["50126", "50034", "50053", "50055", "50057"]);
let krok = 15m;
let lookback = 1h;
let prah = 10;
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType in (neuspech)
| extend Beh = range(bin(TimeGenerated, krok) + krok, bin(TimeGenerated, krok) + lookback, krok)
| mv-expand Beh to typeof(datetime)
| summarize Pokusu = count(), Uctu = dcount(UserPrincipalName) by Beh, IPAddress
| where Uctu >= prah
| sort by Beh asc
```

Očekávaný výsledek: 6 řádků pro `203.0.113.77`, `Beh` / `Pokusu` / `Uctu`: 02:30 / 22 / 22, 02:45 / 33 / 22, 03:00 / 43 / 22, 03:15 / 37 / 22, 03:30 / 21 / 21, 03:45 / 10 / 10.

`Beh` je plánovaný čas běhu a každý řádek jeden alert. Když změníš `krok` na `1h`, zůstane jediný řádek: běh 03:00 se 43 pokusy na 22 účtů.

| | Běh 1 h, lookback 1 h | Běh 15 min, lookback 1 h |
|---|---|---|
| Alertů z útoku | 1 | 6 |
| První zásah | 03:00 | 02:30 |
| S pětiminutovým zpožděním | 03:05 | 02:35 |
| Proti uhodnutému heslu v 02:36:53 | pozdě | o necelé 2 minuty dřív |
| Potřebuje alert grouping | ne | ano |

Volíme **15 minut a 1 hodinu**. Šest alertů spojí alert grouping podle IP adresy do jednoho incidentu. Náskok dvou minut ber s rezervou: počítá s tím, že logy dorazí včas, a analytik je tak rychle stejně nezpracuje. Jistá výhoda je, že se o útoku dozvíš o půl hodiny dřív.

První alert z běhu 02:30 bude mít závažnost Medium, protože úspěch ještě nenastal. Běhy 02:45 až 03:30 už úspěch v okně vidí, a dají High. Běh 03:45 ho nevidí, a dá znovu Medium.

## Úkol 6: SecurityEvent

### Pravidlo na spray nenajde nic

```kql
let prah = 10;
SecurityEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where EventID == 4625
| summarize Pokusu = count(), Uctu = dcount(TargetUserName) by IpAddress, Okno = bin(TimeGenerated, 1h)
| where Uctu >= prah
```

Očekávaný výsledek: 0 řádků.

To je správně. Bez posledního řádku uvidíš 7 řádků a všechny mají `Uctu` = 1. Jeden z nich má ale 16 pokusů: `10.20.1.17` dne 4. 11. v 09:00. Není to spray, nýbrž brute force na jediný účet.

### Pravidlo B: mnoho pokusů na jeden účet

```kql
let prah = 10;
SecurityEvent
| where TimeGenerated between (datetime(2026-11-04T09:00:00Z) .. datetime(2026-11-04T10:00:00Z))
| where EventID == 4625
| summarize TimeGenerated = max(TimeGenerated), PrvniPokus = min(TimeGenerated), Pokusu = count() by IpAddress, Account, TargetUserName, Computer
| where Pokusu >= prah
| extend Domena = tostring(split(Account, "\\")[0])
| project TimeGenerated, PrvniPokus, IpAddress, Domena, TargetUserName, Computer, Pokusu
```

Očekávaný výsledek: 1 řádek: `10.20.1.17`, `ZELENAKANCELAR`, `svc-zaloha`, `ZK-SRV-FILE01`, 16 pokusů od 09:48:00 do 09:57:30.

Ostatní účty mají za celé čtyři dny po jednom neúspěchu, takže práh 10 má i tady rezervu. `Domena` a `TargetUserName` poslouží k mapování účtu.

### Uspěl útočník?

```kql
let prah = 10;
let podezrele = SecurityEvent
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where EventID == 4625
    | summarize Pokusu = count(), PosledniPokus = max(TimeGenerated) by IpAddress, TargetUserName
    | where Pokusu >= prah;
SecurityEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where EventID == 4624
| join kind=inner podezrele on IpAddress, TargetUserName
| where TimeGenerated > PosledniPokus
| project TimeGenerated, Computer, IpAddress, TargetUserName, LogonType, Pokusu, PosledniPokus
```

Očekávaný výsledek: 1 řádek: 4. 11. 10:12:09, `ZK-SRV-FILE01`, `10.20.1.17`, `svc-zaloha`, `LogonType` 10, 16 pokusů, poslední v 09:57:30.

Čtvrt hodiny po posledním neúspěchu se účet přihlásil. `LogonType` 10 je vzdálená plocha. Při běhu každých 15 minut by pravidlo B poprvé zabralo v 10:00, se zpožděním v 10:05, tedy ještě před tímto přihlášením. Stejné pokusy by viděly i běhy 10:15, 10:30 a 10:45: celkem 4 alerty, které seskupení spojí do jednoho incidentu.
