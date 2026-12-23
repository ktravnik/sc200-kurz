# Řešení labu 02: join, let a parsování

Otevři až po vlastním pokusu. Tvůj dotaz může vypadat jinak. Důležité je, aby seděl výsledek a abys uměl vysvětlit proč.

Všechny dotazy proběhly v offline enginu, který používá pískoviště, a výsledky souhlasí. V Azure Data Exploreru jsme je nezkoušeli. Když ti něco vyjde jinak, porovnej to s příslušným CSV v `labs/data/`.

Časy jsou v UTC. Každý blok je samostatný dotaz. Online nad něj vlož bloky `let` s tabulkami z `labs/data/data.kql`.

## Úkol 1: let

```kql
let Zacatek = datetime(2026-11-02);
let Konec = datetime(2026-11-06);
let PodezrelaIP = "203.0.113.77";
SigninLogs
| where TimeGenerated between (Zacatek .. Konec)
| where IPAddress == PodezrelaIP
| summarize Pokusy = count(), Ucty = dcount(UserPrincipalName), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by ResultType
| sort by Pokusy desc
```

Očekávaný výsledek: 3 řádky, dohromady 44 pokusů.

| ResultType | Pokusy | Ucty | Prvni | Posledni |
|---|---:|---:|---|---|
| 50126 | 31 | 16 | 2026-11-02 02:10:02 | 2026-11-02 02:51:29 |
| 50034 | 12 | 6 | 2026-11-02 02:13:46 | 2026-11-02 02:53:27 |
| 0 | 1 | 1 | 2026-11-02 02:36:53 | 2026-11-02 02:36:53 |

Vysvětlení: Tři `let` nahoře drží všechno, co budeš měnit. Význam kódů najdeš přímo v datech ve sloupci `ResultDescription`: 50126 je špatné jméno nebo heslo, 50034 neexistující účet. U hodnoty `0` je popis prázdný, jde o úspěšné přihlášení. Jedna adresa, mnoho účtů a málo pokusů na každý, to je vzorec password spray. `dcount()` je obecně odhad, u tak malých čísel ale čekej 16, 6 a 1.

## Úkol 2a: join kind=inner

```kql
let PodezrelaIP = "203.0.113.77";
let DruhaIP = "198.51.100.23";
let Neuspechy = SigninLogs
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where IPAddress == PodezrelaIP and ResultType != "0"
    | project NeuspechCas = TimeGenerated, UserPrincipalName;
let Uspechy = SigninLogs
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where IPAddress == DruhaIP and ResultType == "0"
    | project UspechCas = TimeGenerated, UserPrincipalName;
Neuspechy
| join kind=inner (Uspechy) on UserPrincipalName
| project UserPrincipalName, NeuspechCas, UspechCas
| sort by UserPrincipalName asc, NeuspechCas asc
```

Očekávaný výsledek: 3 řádky.

| UserPrincipalName | NeuspechCas | UspechCas |
|---|---|---|
| lucie.horakova@zelenakancelar.example | 2026-11-02 02:15:49 | 2026-11-04 11:02:33 |
| lucie.horakova@zelenakancelar.example | 2026-11-02 02:47:02 | 2026-11-04 11:02:33 |
| tomas.kral@zelenakancelar.example | 2026-11-02 02:24:56 | 2026-11-02 19:32:18 |

Vysvětlení: Vlevo je 43 neúspěšných pokusů, vpravo 2 úspěšná přihlášení. `inner` spáruje každý levý řádek, který má vpravo stejný klíč. Lucie má vlevo dva pokusy, proto dva řádky.

## Úkol 2b: join bez kind, tedy innerunique

```kql
let PodezrelaIP = "203.0.113.77";
let DruhaIP = "198.51.100.23";
let Neuspechy = SigninLogs
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where IPAddress == PodezrelaIP and ResultType != "0"
    | project NeuspechCas = TimeGenerated, UserPrincipalName;
let Uspechy = SigninLogs
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where IPAddress == DruhaIP and ResultType == "0"
    | project UspechCas = TimeGenerated, UserPrincipalName;
Neuspechy
| join (Uspechy) on UserPrincipalName
| project UserPrincipalName, NeuspechCas, UspechCas
| sort by UserPrincipalName asc
```

Očekávaný výsledek: 2 řádky, jeden pro `lucie.horakova@zelenakancelar.example` a jeden pro `tomas.kral@zelenakancelar.example`.

Vysvětlení: Výchozí druh je `innerunique`, který před spojením zbaví levou stranu duplicitních klíčů. Jeden pokus o Luciin účet se proto ztratil. Který z nich zůstane, podklady neříkají, takže na `NeuspechCas` u Lucie nespoléhej. Když počítáš události, piš `kind=inner`.

## Úkol 2c: join kind=leftanti

```kql
let PodezrelaIP = "203.0.113.77";
let DruhaIP = "198.51.100.23";
let Neuspechy = SigninLogs
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where IPAddress == PodezrelaIP and ResultType != "0"
    | project NeuspechCas = TimeGenerated, UserPrincipalName;
let Uspechy = SigninLogs
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where IPAddress == DruhaIP and ResultType == "0"
    | project UspechCas = TimeGenerated, UserPrincipalName;
Neuspechy
| join kind=leftanti (Uspechy) on UserPrincipalName
| summarize Pokusy = count() by UserPrincipalName
| sort by UserPrincipalName asc
```

Očekávaný výsledek: 20 řádků (účtů), u každého `Pokusy` = 2, dohromady 40 pokusů. Lucie ani Tomáš v seznamu nejsou.

Vysvětlení: `leftanti` nechá jen levé řádky bez protějšku vpravo. Kontrola: 43 neúspěchů minus 3 řádky z úkolu 2a je 40. Sloupec `UspechCas` tu použít nejde, protože `leftanti` vrací jen sloupce levé tabulky. Pozor na závěr: tyto účty se nepřihlásily z druhé adresy. To ještě neznamená, že jsou v pořádku.

## Úkol 3: union

```kql
let Zacatek = datetime(2026-11-02);
let Konec = datetime(2026-11-06);
let PodezrelaIP = "203.0.113.77";
union
    (CommonSecurityLog
    | where TimeGenerated between (Zacatek .. Konec) and SourceIP == PodezrelaIP
    | project TimeGenerated, Zdroj = "Firewall", Detail = strcat(DeviceAction, " port ", tostring(DestinationPort))),
    (SigninLogs
    | where TimeGenerated between (Zacatek .. Konec) and IPAddress == PodezrelaIP
    | project TimeGenerated, Zdroj = "Entra ID", Detail = strcat(UserPrincipalName, " ", ResultType)),
    (Syslog
    | where TimeGenerated between (Zacatek .. Konec) and SyslogMessage has PodezrelaIP
    | project TimeGenerated, Zdroj = "Linux", Detail = SyslogMessage)
| summarize Udalosti = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by Zdroj
| sort by Prvni asc
```

Očekávaný výsledek: 3 řádky, dohromady 64 událostí.

| Zdroj | Udalosti | Prvni | Posledni |
|---|---:|---|---|
| Firewall | 8 | 2026-11-02 01:55:00 | 2026-11-02 01:55:49 |
| Entra ID | 44 | 2026-11-02 02:10:02 | 2026-11-02 02:53:27 |
| Linux | 12 | 2026-11-02 03:05:00 | 2026-11-02 03:10:41 |

Vysvětlení: `union` skládá řádky pod sebe. Každá větev filtruje sama a `project` dá všem stejné sloupce. Výsledek čti jako příběh: sken portů, zkoušení hesel do cloudu, zkoušení hesel na linuxový server. Když poslední dva řádky nahradíš řádkem `| sort by TimeGenerated asc`, uvidíš celou osu 64 událostí.

## Úkol 4a: parse a nerozebrané řádky

```kql
Syslog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ProcessName == "sshd"
| parse SyslogMessage with "Failed password for " Cil:string " from " Ip:string " port " Port:int " ssh2"
| summarize Radky = count(), Nerozebrane = countif(isempty(Ip))
```

Očekávaný výsledek: 1 řádek, `Radky` = 16, `Nerozebrane` = 4.

Vysvětlení: Čtyři zprávy začínají `Accepted publickey`, vzoru tedy neodpovídají. `parse` je ve výsledku nechá, jen s prázdnými novými sloupci.

## Úkol 4b: parse-where a počty podle účtu

```kql
Syslog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ProcessName == "sshd"
| parse-where SyslogMessage with "Failed password for " Cil:string " from " Ip:string " port " Port:int " ssh2"
| extend NeexistujiciUcet = Cil startswith "invalid user "
| extend Ucet = replace_string(Cil, "invalid user ", "")
| summarize Pokusy = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by Ucet, NeexistujiciUcet, Ip
| sort by Prvni asc
```

Očekávaný výsledek: 4 řádky, dohromady 12 pokusů, všechny z `203.0.113.77`.

| Ucet | NeexistujiciUcet | Pokusy | Prvni | Posledni |
|---|---|---:|---|---|
| root | false | 3 | 2026-11-02 03:05:00 | 2026-11-02 03:09:08 |
| admin | true | 3 | 2026-11-02 03:05:31 | 2026-11-02 03:09:39 |
| oracle | true | 3 | 2026-11-02 03:06:02 | 2026-11-02 03:10:10 |
| ubuntu | true | 3 | 2026-11-02 03:06:33 | 2026-11-02 03:10:41 |

Vysvětlení: `parse-where` nerozebrané řádky zahodí, zbude jich 12. Text `invalid user ` se u některých zpráv dostane do sloupce `Cil`, proto z něj nejdřív uděláš příznak a pak ho odstraníš. Úspěšné přihlášení z této adresy v `Syslog` není.

## Úkol 5: parse_json

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation == "New-InboxRule"
| extend P = parse_json(Parameters)
| project TimeGenerated, UserId, ClientIP, Pravidlo = tostring(P[0].Value), DruhyParametr = tostring(P[1].Name), Slozka = tostring(P[2].Value)
| sort by TimeGenerated asc
```

Očekávaný výsledek: 2 řádky.

| TimeGenerated | UserId | ClientIP | Pravidlo | DruhyParametr | Slozka |
|---|---|---|---|---|---|
| 2026-11-02 19:41:05 | tomas.kral@zelenakancelar.example | 198.51.100.23 | . | SubjectOrBodyContainsWords | RSS Feeds |
| 2026-11-04 09:22:10 | hana.ruzickova@zelenakancelar.example | 192.0.2.10 | Newslettery | From | Newslettery |

Vysvětlení: `Parameters` je text, ve kterém je zapsané pole JSON. Teprve po `parse_json()` funguje `P[0].Value`. Tomášovo pravidlo se jmenuje jen tečkou a vzniklo z adresy z úkolu 2. Hanino pravidlo třídí newslettery a přišlo z firemní adresy, takže vypadá běžně. Zároveň vidíš slabinu: druhý parametr je u každého jiný, číslo pozice tedy není spolehlivé.

## Úkol 6a: mv-expand a hledání podle jména

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation == "New-InboxRule"
| extend P = parse_json(Parameters)
| mv-expand P
| extend Nazev = tostring(P.Name), Hodnota = tostring(P.Value)
| where Nazev == "MoveToFolder"
| project UserId, Nazev, Hodnota
| sort by UserId asc
```

Očekávaný výsledek: 2 řádky, `hana.ruzickova@zelenakancelar.example` s hodnotou `Newslettery` a `tomas.kral@zelenakancelar.example` s hodnotou `RSS Feeds`. Bez řádku `where Nazev == ...` je řádků 7 (Tomáš 4, Hana 3).

Vysvětlení: `mv-expand` udělá z každého parametru vlastní řádek. Pak hledáš podle jména a na pořadí nezáleží. To je bezpečnější než `P[2]`.

## Úkol 6b: mv-expand a prázdné pole

```kql
AlertInfo
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| extend Technika = parse_json(AttackTechniques)
| mv-expand Technika to typeof(string)
| project Timestamp, Title, Technika
| sort by Timestamp asc
```

Očekávaný výsledek: 5 řádků, i když `AlertInfo` má 8 výstrah.

| Timestamp | Title | Technika |
|---|---|---|
| 2026-11-02 02:58:00 | Password Spray | Password Spraying (T1110.003) |
| 2026-11-02 19:45:00 | Suspicious inbox manipulation rule | Email Hiding Rules (T1564.008) |
| 2026-11-03 08:52:00 | Suspicious PowerShell command line | PowerShell (T1059.001) |
| 2026-11-03 09:10:00 | Connection to a custom network indicator | Web Protocols (T1071.001) |
| 2026-11-04 11:40:00 | Mass download by a single user | Sharepoint (T1213.002) |

Vysvětlení: Tři výstrahy mají v `AttackTechniques` prázdné pole `[]` a `mv-expand` z prázdného pole žádný řádek nevytvoří. Zmizely `Unwanted software was prevented`, `Email reported by user as not junk` a `Unfamiliar sign-in properties`. Kdybys z takového dotazu počítal výstrahy, tři ti budou chybět.

## Úkol 7a: arg_max, poslední záznam účtu

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where UserPrincipalName in ("tomas.kral@zelenakancelar.example", "lucie.horakova@zelenakancelar.example")
| summarize arg_max(TimeGenerated, IPAddress, Location, ResultType) by UserPrincipalName
| sort by UserPrincipalName asc
```

Očekávaný výsledek: 2 řádky.

| UserPrincipalName | TimeGenerated | IPAddress | Location | ResultType |
|---|---|---|---|---|
| lucie.horakova@zelenakancelar.example | 2026-11-05 10:00:33 | 192.0.2.10 | CZ | 0 |
| tomas.kral@zelenakancelar.example | 2026-11-05 12:03:43 | 192.0.2.10 | CZ | 0 |

Vysvětlení: `arg_max(TimeGenerated, ...)` najde řádek s nejvyšším časem a vrátí z něj i další sloupce. Samotné `max(TimeGenerated)` by vrátilo jen čas. Oba poslední záznamy jsou z Česka a vypadají klidně. Poslední stav tedy o útoku nemusí nic prozradit.

## Úkol 7b: arg_max až po filtru

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RiskLevelDuringSignIn == "high"
| summarize arg_max(TimeGenerated, IPAddress, Location, ResultType) by UserPrincipalName
| sort by UserPrincipalName asc
```

Očekávaný výsledek: 2 řádky.

| UserPrincipalName | TimeGenerated | IPAddress | Location | ResultType |
|---|---|---|---|---|
| lucie.horakova@zelenakancelar.example | 2026-11-05 07:51:40 | 198.51.100.23 | SG | 50126 |
| tomas.kral@zelenakancelar.example | 2026-11-02 19:32:18 | 198.51.100.23 | SG | 0 |

Vysvětlení: Hodnotu `high` mají v datech jen 4 záznamy, všechny z adresy `198.51.100.23`. Filtr před `arg_max` změnil otázku z „jaký je poslední záznam“ na „jaký je poslední záznam s vysokým rizikem“. Lucie má poslední takový pokus neúspěšný, úspěšný byl den předtím (úkol 2a).

## Úkol 8: časové okno kolem události

```kql
let Okno = 30m;
let Kliknuti = UrlClickEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where IsClickedThrough == true
    | project KlikCas = Timestamp, AccountUpn, Url;
let Procesy = DeviceProcessEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | project ProcesCas = Timestamp, AccountUpn, DeviceName, FileName, InitiatingProcessFileName;
Kliknuti
| join kind=inner (Procesy) on AccountUpn
| where ProcesCas between (KlikCas .. (KlikCas + Okno))
| project KlikCas, ProcesCas, PoKliknuti = ProcesCas - KlikCas, DeviceName, FileName, InitiatingProcessFileName
| sort by ProcesCas asc
```

Očekávaný výsledek: 6 řádků, všechny ze zařízení `zk-nb-07.zelenakancelar.example`, `KlikCas` je vždy 2026-11-03 08:37:44. S oknem `10m` zbudou první 3 řádky.

| ProcesCas | PoKliknuti | FileName | InitiatingProcessFileName |
|---|---|---|---|
| 2026-11-03 08:40:51 | 00:03:07 | winword.exe | explorer.exe |
| 2026-11-03 08:41:07 | 00:03:23 | powershell.exe | winword.exe |
| 2026-11-03 08:44:34 | 00:06:50 | splwow64.exe | winword.exe |
| 2026-11-03 09:05:10 | 00:27:26 | whoami.exe | powershell.exe |
| 2026-11-03 09:05:42 | 00:27:58 | net.exe | powershell.exe |
| 2026-11-03 09:06:30 | 00:28:46 | nltest.exe | powershell.exe |

Vysvětlení: `join` spáruje podle uživatele, časové okno pak řeší až `where` za ním. Bez něj by přibyl i proces z dalšího dne (`mstsc.exe`, 4. 11. v 10:11:49). Okno je kompromis: 10 minut by zahodilo průzkum přes `whoami`, `net` a `nltest`. Blízkost v čase není důkaz. `splwow64.exe` spustil Word s jiným dokumentem (`nabidka.docx`, vidíš to v `InitiatingProcessCommandLine`) a k příloze nepatří.

## Co z toho plyne

Adresa `203.0.113.77` skenovala firewall, zkoušela hesla do Entra ID a pak na linuxový server. Účty Tomáše a Lucie se později úspěšně přihlásily z další adresy, `198.51.100.23`. Z ní vzniklo i pravidlo schovávající poštu. Lucie mezitím klikla na odkaz a na jejím notebooku se spustil PowerShell z Wordu. Celý příběh složíš v labu 03.
