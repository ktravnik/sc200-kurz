# Řešení: Lab 01, KQL základy

Otevři až po vlastním pokusu. Jiný zápis se stejným výsledkem je taky správně. Časy jsou v UTC, kromě sloupce `MistniCas` v úkolu 4. Všechny dotazy proběhly v offline enginu, který používá pískoviště, a výsledky souhlasí. V Azure Data Exploreru jsme je nezkoušeli.

## Úkol 1: Kolik e-mailů

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-03 00:00:00) .. datetime(2026-11-03 23:59:59))
| count
```

Očekávaný výsledek: jeden řádek s číslem **29**.

`between` zahrnuje obě krajní hodnoty. `count` bez závorek je samostatný operátor a vrátí jediné číslo.

## Úkol 2: Co neskončilo v doručené poště

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| where DeliveryAction != "Delivered"
| project Timestamp, SenderFromAddress, RecipientEmailAddress, DeliveryAction, ThreatTypes
| sort by Timestamp asc
```

Očekávaný výsledek: 5 řádků, všechny mají `DeliveryAction` rovno `Junked`.

| Timestamp | SenderFromAddress | RecipientEmailAddress | ThreatTypes |
|---|---|---|---|
| 2026-11-02 11:16:37 | akce@slevy-zdarma.example | hana.ruzickova@zelenakancelar.example | Spam |
| 2026-11-03 08:14:24 | fakturace@zelena-kancelar.example | filip.marek@zelenakancelar.example | Phish |
| 2026-11-03 08:14:25 | fakturace@zelena-kancelar.example | hana.ruzickova@zelenakancelar.example | Phish |
| 2026-11-04 10:37:52 | akce@slevy-zdarma.example | tereza.pokorna@zelenakancelar.example | Spam |
| 2026-11-05 09:02:00 | akce@slevy-zdarma.example | filip.marek@zelenakancelar.example | Spam |

Všimni si domény `zelena-kancelar.example`. Firma má `zelenakancelar.example`, bez pomlčky. Tenhle dotaz ukazuje jen zachycené kusy: stejná zpráva přišla dalším čtyřem lidem jako `Delivered`. K phishingu se vrátíš v labu 03.

## Úkol 3: Pět nejnovějších přihlášení

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| top 5 by TimeGenerated desc
| project TimeGenerated, UserPrincipalName, IPAddress, Location, ResultType
```

Očekávaný výsledek: 5 řádků, všechny z 5. listopadu, `Location` je CZ a `ResultType` 0.

| TimeGenerated | UserPrincipalName | IPAddress |
|---|---|---|
| 2026-11-05 15:58:27 | martin.dvorak@zelenakancelar.example | 192.0.2.10 |
| 2026-11-05 15:55:16 | david.jelinek@zelenakancelar.example | 192.0.2.20 |
| 2026-11-05 15:33:46 | jakub.prochazka@zelenakancelar.example | 192.0.2.10 |
| 2026-11-05 15:12:08 | david.jelinek@zelenakancelar.example | 192.0.2.20 |
| 2026-11-05 14:28:45 | david.jelinek@zelenakancelar.example | 192.0.2.20 |

`top` řadí a zároveň omezuje počet. `take 5` by vrátil libovolných pět řádků.

## Úkol 4: Kdo spustil PowerShell

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| where FileName =~ "powershell.exe"
| extend MistniCas = Timestamp + 1h
| project MistniCas, DeviceName, AccountName, InitiatingProcessFileName, ProcessCommandLine
| sort by MistniCas asc
```

Očekávaný výsledek: 9 řádků. První má `MistniCas` 2026-11-02 09:40:00, poslední 2026-11-05 09:52:00. Tabulka je shrnuje podle rodičovského procesu:

| InitiatingProcessFileName | Řádků | AccountName | Co dělá příkaz |
|---|---:|---|---|
| cmd.exe | 4 | ondrej.benes | spouští skript `kontrola-disku.ps1` |
| zk-sprava.exe | 4 | system | kódovaný příkaz nástroje pro správu zařízení |
| winword.exe | 1 | lucie.horakova | kódovaný příkaz spuštěný z Wordu, místní čas 2026-11-03 09:41:07 |

Kódovaný příkaz sám o sobě útok neznamená, tady ho používá i správa zařízení. Rozhoduje souvislost: kdo proces spustil a pod jakým účtem. `extend` přidal vypočtený sloupec, `project` pak nechal jen ty vyjmenované.

## Úkol 5: Kam pošta teče

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| summarize Pocet = count() by EmailDirection, DeliveryAction
| sort by Pocet desc
```

Očekávaný výsledek: 4 řádky, dohromady 76 e-mailů.

| EmailDirection | DeliveryAction | Pocet |
|---|---|---:|
| Inbound | Delivered | 34 |
| Outbound | Delivered | 19 |
| Intra-org | Delivered | 18 |
| Inbound | Junked | 5 |

Každá kombinace hodnot za `by` dostane jeden řádek. Součet počtů odpovídá celé tabulce, což je dobrá rychlá kontrola.

## Úkol 6: Odkud přicházejí neúspěchy

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| where ResultType != "0"
| summarize Neuspesne = count() by IPAddress
| top 3 by Neuspesne desc
```

Očekávaný výsledek: 3 řádky.

| IPAddress | Neuspesne |
|---|---:|
| 203.0.113.77 | 43 |
| 192.0.2.10 | 5 |
| 192.0.2.20 | 4 |

Celkem je neúspěšných záznamů 57. Adresy `192.0.2.10` a `192.0.2.20` používá běžně mnoho zaměstnanců, pár neúspěchů tam nepřekvapí. „Neúspěšné“ navíc neznamená jen špatné heslo: pět záznamů má kód 50074 s popisem *Strong Authentication is required*. Důvod vždycky čti ve sloupci `ResultDescription`.

## Úkol 7: Neúspěchy po hodinách

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| where ResultType != "0"
| summarize Neuspesne = count() by Hodina = bin(TimeGenerated, 1h)
| sort by Hodina asc
```

Očekávaný výsledek: 13 řádků. Vyčnívá první, **2026-11-02 02:00** s počtem **43**. Hodina 2026-11-05 07:00 má 3, všech ostatních jedenáct má po 1.

`bin(TimeGenerated, 1h)` zaokrouhlí čas dolů na celou hodinu, takže 02:10 i 02:53 spadnou do skupiny 02:00. Hodiny bez neúspěchu se neukážou, protože pro ně neexistuje žádný řádek.

## Úkol 8: Jedna adresa, hodně účtů

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| where ResultType != "0"
| summarize Pokusy = count(), Ucty = dcount(UserPrincipalName), Poprve = min(TimeGenerated), Naposledy = max(TimeGenerated) by IPAddress
| where Ucty >= 5
```

Očekávaný výsledek: 1 řádek.

| IPAddress | Pokusy | Ucty | Poprve | Naposledy |
|---|---:|---:|---|---|
| 203.0.113.77 | 43 | 22 | 2026-11-02 02:10:02 | 2026-11-02 02:53:27 |

Dva `where` dělají různou práci: ty před `summarize` vybírají události, ten za ním vybírá hotové skupiny. Druhá v pořadí by byla `192.0.2.10` se čtyřmi účty, ta prahem neprojde.

Málo pokusů na každý z mnoha účtů je typický obraz útoku zvaného **password spray**. Práh 5 jsme zvolili pro tahle data, není to obecné pravidlo. `dcount()` je u velkých dat odhad.

## Úkol 9: Co spouští Word

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| where InitiatingProcessFileName =~ "winword.exe"
| summarize Pocet = count(), Zarizeni = dcount(DeviceName) by FileName
| sort by Pocet asc
```

Očekávaný výsledek: 2 řádky.

| FileName | Pocet | Zarizeni |
|---|---:|---:|
| powershell.exe | 1 | 1 |
| splwow64.exe | 14 | 10 |

Co se děje na deseti zařízeních, je v téhle firmě běžné. PowerShell spuštěný z Wordu se objevil jednou, na `zk-nb-07`, a zaslouží si prověření. Při lovu proto často řadíš vzestupně: zajímá tě, co je vzácné.

## Úkol 10a: Mnoho neúspěchů a pak úspěch

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| extend Neuspech = iff(ResultType == "0", 0, 1)
| summarize Pokusy = count(), Neuspesne = sum(Neuspech), Ucty = dcount(UserPrincipalName) by IPAddress
| extend Uspesne = Pokusy - Neuspesne
| where Neuspesne >= 10 and Uspesne >= 1
| project IPAddress, Pokusy, Neuspesne, Uspesne, Ucty
```

Očekávaný výsledek: 1 řádek.

| IPAddress | Pokusy | Neuspesne | Uspesne | Ucty |
|---|---:|---:|---:|---:|
| 203.0.113.77 | 44 | 43 | 1 | 22 |

Tentokrát nesmíš úspěchy odfiltrovat na začátku, jinak bys je neměl z čeho spočítat. Pomocný sloupec s nulou a jedničkou je jednoduchý trik: jeho součet je počet neúspěchů. Kratší zápis je `countif(ResultType != "0")`, výsledek vyjde stejně.

## Úkol 10b: Který účet

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| where IPAddress == "203.0.113.77" and ResultType == "0"
| project TimeGenerated, UserPrincipalName, AppDisplayName, AuthenticationRequirement
```

Očekávaný výsledek: 1 řádek: 2026-11-02 02:36:53, `tomas.kral@zelenakancelar.example`, Office 365 Exchange Online, `singleFactorAuthentication`.

Přihlášení proběhlo uprostřed série neúspěchů a stačil k němu jediný faktor.

## Shrnutí příběhu

Mezi 02:10 a 02:54 UTC zkoušela adresa 203.0.113.77 hesla u 22 účtů a u jednoho, `tomas.kral`, uspěla. Pro analytika je to silný podnět k prověření účtu. Samotný dotaz ale neřekne, co se dělo potom, na to potřebuješ další tabulky.
