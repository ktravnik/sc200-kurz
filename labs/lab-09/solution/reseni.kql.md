# Lab 09: řešení v KQL

Otevři až po vlastním pokusu. Každý blok je samostatný dotaz a jde celý zkopírovat do pískoviště. Všechny časy jsou v UTC. Pořadí názvů uvnitř seznamů z `make_set` nerozhoduje.

## Úkol 1a: Přehled alertů

```kql
let Dukazy = AlertEvidence
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | summarize Dukazu = count() by AlertId;
AlertInfo
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| join kind=leftouter Dukazy on AlertId
| extend Poradi = case(Severity == "High", 1, Severity == "Medium", 2, Severity == "Low", 3, 4)
| sort by Poradi asc, Timestamp asc
| project Timestamp, Severity, Title, Category, Dukazu, AlertId
```

Očekávaný výsledek: 8 řádků, důkazů je dohromady 16.

| Čas | Závažnost | Alert | Důkazů | Incident |
|---|---|---|---:|---|
| 2. 11. 02:58 | High | Password Spray | 2 | 4101 |
| 3. 11. 08:52 | High | Suspicious PowerShell command line | 3 | 4103 |
| 3. 11. 09:10 | High | Connection to a custom network indicator | 2 | 4103 |
| 2. 11. 19:45 | Medium | Suspicious inbox manipulation rule | 2 | 4101 |
| 4. 11. 11:40 | Medium | Mass download by a single user | 3 | 4103 |
| 4. 11. 13:31 | Low | Email reported by user as not junk | 1 | 4104 |
| 5. 11. 11:05 | Low | Unfamiliar sign-in properties | 2 | 4105 |
| 2. 11. 10:12 | Informational | Unwanted software was prevented | 1 | 4102 |

Vysvětlení: Řadit přímo podle textu `Severity` nejde, abeceda by dala Informational před Low a Medium. Proto si `case` vyrobí číslo. `leftouter` by nechal i alert bez důkazů. Číslo incidentu v tabulkách není, doplnili jsme ho z `incident.json` podle `AlertId`.

## Úkol 1b: Entity ve více alertech

```kql
AlertEvidence
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| extend Hodnoty = pack_array(AccountUpn, RemoteIP, DeviceName)
| mv-expand Entita = Hodnoty to typeof(string)
| where isnotempty(Entita)
| summarize Alertu = dcount(AlertId), Nazvy = make_set(Title) by Entita
| where Alertu > 1
| sort by Entita asc
```

Očekávaný výsledek: 4 řádky, každá entita ve 2 alertech.

| Entita | Alerty | Incidenty |
|---|---|---|
| `198.51.100.23` | inbox manipulation rule, Mass download | **4101 i 4103** |
| `lucie.horakova@zelenakancelar.example` | PowerShell, Mass download | 4103 |
| `tomas.kral@zelenakancelar.example` | Password Spray, inbox manipulation rule | 4101 |
| `zk-nb-07.zelenakancelar.example` | PowerShell, custom network indicator | 4103 |

Vysvětlení: Jeden řádek důkazu může nést účet i zařízení, proto z něj `mv-expand` udělá víc řádků. `dcount(AlertId)` počítá alerty, ne řádky: notebook má v důkazech 4 řádky, ale jen 2 alerty. Mezi incidenty vede jediný most, adresa `198.51.100.23`.

## Úkol 2a: Uspěl password spray?

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where IPAddress == "203.0.113.77"
| summarize Pokusu = count(), Uctu = dcount(UserPrincipalName), Uspesnych = countif(ResultType == "0"), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated)
```

Očekávaný výsledek: 1 řádek: 44 pokusů, 22 účtů, **1 úspěšné** přihlášení, od 02:10:02 do 02:53:27 dne 2. 11.

Vysvětlení: Komentář noční směny „nikdo se nepřihlásil“ neplatí. Kdo ho převezme bez kontroly, zařadí incident 4101 moc nízko.

Kdo to byl:

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where IPAddress == "203.0.113.77" and ResultType == "0"
| project TimeGenerated, UserPrincipalName, Location, AppDisplayName, AuthenticationRequirement
```

Očekávaný výsledek: 1 řádek: 2. 11. 02:36:53, `tomas.kral@zelenakancelar.example`, NL, Office 365 Exchange Online, `singleFactorAuthentication`.

Vysvětlení: Stačilo heslo, druhý faktor nikdo nechtěl.

## Úkol 2b: Kdo přišel ze společné adresy

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where IPAddress == "198.51.100.23"
| project TimeGenerated, UserPrincipalName, ResultType, AuthenticationRequirement, AppDisplayName
| sort by TimeGenerated asc
```

Očekávaný výsledek: 4 řádky.

| Čas | Účet | ResultType |
|---|---|---|
| 2. 11. 19:32:18 | tomas.kral | 0, úspěch |
| 4. 11. 11:02:33 | lucie.horakova | 0, úspěch |
| 5. 11. 07:50:12 | lucie.horakova | 50126, špatné heslo |
| 5. 11. 07:51:40 | lucie.horakova | 50126, špatné heslo |

Vysvětlení: Dva účty ze stejné singapurské adresy, pokaždé jen s heslem. To je silný důvod oba incidenty sloučit. Poslední dva řádky přišly až po resetu Luciina hesla: útočník to pořád zkouší.

## Úkol 3a: Michal a Berlín

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where UserPrincipalName == "michal.urban@zelenakancelar.example" and ResultType == "0"
| extend Zarizeni = tostring(DeviceDetail.displayName)
| summarize Pocet = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by IPAddress, Location, AuthenticationRequirement, Zarizeni
| sort by Prvni asc
```

Očekávaný výsledek: 3 řádky, všechny ze zařízení `ZK-NB-10`.

| Adresa | Země | Ověření | Počet | První | Poslední |
|---|---|---|---:|---|---|
| 192.0.2.10 | CZ | singleFactorAuthentication | 3 | 2. 11. 09:24:42 | 2. 11. 15:42:09 |
| 198.51.100.110 | CZ | multiFactorAuthentication | 2 | 2. 11. 11:46:02 | 3. 11. 07:21:05 |
| 192.0.2.88 | DE | multiFactorAuthentication | 3 | 3. 11. 07:55:00 | 4. 11. 08:05:00 |

Vysvětlení: Z Berlína se hlásí stejný notebook a pokaždé s MFA. Všimni si ale, že mezi Prahou v 07:21 a Berlínem v 07:55 je jen 34 minut. Samotná data by tedy k uzavření nestačila. Vysvětluje to až komentář v `incident.json`: VPN s výstupem v Praze a cesta ověřená zpětným voláním i u vedoucího.

## Úkol 3b: Stopy programu na zk-nb-12

```kql
let Procesy = DeviceProcessEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where DeviceName startswith "zk-nb-12"
    | summarize Udalosti = count(), SProgramem = countif(FileName contains "lista-prohlizece" or ProcessCommandLine contains "lista-prohlizece")
    | extend Zdroj = "DeviceProcessEvents";
let Soubory = DeviceFileEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where DeviceName startswith "zk-nb-12"
    | summarize Udalosti = count(), SProgramem = countif(FileName contains "lista-prohlizece")
    | extend Zdroj = "DeviceFileEvents";
union Procesy, Soubory
| project Zdroj, Udalosti, SProgramem
| sort by Zdroj asc
```

Očekávaný výsledek: 2 řádky: `DeviceFileEvents` 3 události, 0 s programem; `DeviceProcessEvents` 5 událostí, 0 s programem.

Vysvětlení: Nula u programu a nenulový počet událostí říká, že notebook data posílá, jen v nich program není. To odpovídá názvu alertu „was prevented“. Není to ale důkaz, že se program nikdy nespustil, tabulky obsahují jen vzorek událostí.

## Úkol 3c: Eva a podvodná faktura

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Vsech = count(), ProEvu = countif(RecipientEmailAddress == "eva.novotna@zelenakancelar.example"), PodvodnychPrijemcu = dcountif(RecipientEmailAddress, SenderFromDomain == "zelena-kancelar.example"), PodvodnychDorucenych = countif(SenderFromDomain == "zelena-kancelar.example" and DeliveryAction == "Delivered")
```

Očekávaný výsledek: 1 řádek: `Vsech` 76, `ProEvu` 0, `PodvodnychPrijemcu` 6, `PodvodnychDorucenych` 4.

Vysvětlení: Eva mezi příjemci podvodné faktury není. Nemáš ale žádnou zprávu pro ni a alert nemá `NetworkMessageId`, takže nevíš, co nahlásila. Rozhodnout nejde a nejde to ani odhadnout.

## Úkol 4a: Zařízení, na které žádný alert neukazuje

```kql
let ZarizeniVAlertech = AlertEvidence
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where isnotempty(DeviceName)
    | distinct DeviceName;
DeviceLogonEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where isnotempty(RemoteDeviceName)
| join kind=leftanti ZarizeniVAlertech on DeviceName
| summarize Uspech = countif(ActionType == "LogonSuccess"), Selhani = countif(ActionType == "LogonFailed"), Poprve = min(Timestamp) by AccountName, RemoteDeviceName, DeviceName
| sort by Poprve asc
```

Očekávaný výsledek: 2 řádky, oba míří na `zk-srv-file01.zelenakancelar.example`.

| Účet | Odkud | Úspěch | Selhání | Poprvé |
|---|---|---:|---:|---|
| ondrej.benes | zk-nb-06 | 2 | 0 | 2. 11. 09:15:00 |
| svc-zaloha | zk-nb-07 | 1 | 4 | 4. 11. 09:48:00 |

Vysvětlení: `leftanti` nechá jen zařízení, která v žádném alertu nejsou. Ondřej je správce a pracuje ze svého notebooku. Servisní účet z Luciina notebooku, čtyři selhání a pak úspěch, to je boční pohyb. Souborový server tedy patří do rozsahu, i když k němu žádný alert nepřišel.

Kolik pokusů to bylo doopravdy, říká log serveru:

```kql
SecurityEvent
| where TimeGenerated between (datetime(2026-11-04) .. datetime(2026-11-05))
| where TargetUserName == "svc-zaloha" and IpAddress == "10.20.1.17"
| summarize Pocet = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by EventID, LogonType
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky: `4625` (typ 3) 16krát od 09:48:00 do 09:57:30 a `4624` (typ 10, vzdálená plocha) jednou v 10:12:09.

Vysvětlení: `DeviceLogonEvents` v těchto datech zachytil jen 4 z 16 selhání. Do zprávy patří číslo z podrobnějšího zdroje a jeho název.

## Úkol 4b: Kolik dat odešlo

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DestinationIP == "203.0.113.145"
| summarize Spojeni = count(), Odeslano = sum(SentBytes), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by SourceIP
| extend MB = round(Odeslano / 1000000.0, 1)
| sort by Odeslano desc
```

Očekávaný výsledek: 2 řádky.

| Zdroj | Spojení | Bajtů | MB | Kdy |
|---|---:|---:|---:|---|
| 10.20.0.10 (`zk-srv-file01`) | 1 | 46310244 | 46.3 | 4. 11. 10:40:31 |
| 10.20.1.17 (`zk-nb-07`) | 6 | 7122 | 0 | 3. 11. 08:42:19 až 11:12:11 |

Vysvětlení: Notebook jen udržoval spojení, data odešla ze serveru. Obsah přenosu firewall nevidí. Že šlo o archiv `zal.7z`, je závěr z času a velikosti (viz další dotaz), ne přímý důkaz.

Co se na serveru chystalo:

```kql
DeviceFileEvents
| where Timestamp between (datetime(2026-11-04) .. datetime(2026-11-05))
| where DeviceName startswith "zk-srv-file01" and InitiatingProcessAccountName == "svc-zaloha"
| project Timestamp, FileName, FileSize, InitiatingProcessFileName
| sort by Timestamp asc
```

Očekávaný výsledek: 7 řádků od 10:20:15 do 10:32:05: šest dokumentů (`mzdy-2026.xlsx`, `smlouvy-dodavatele.docx`, `zakaznici.csv`, `rozpocet-2027.xlsx`, `personalni-prehled.xlsx`, `ceny-nakup.xlsx`) a nakonec archiv `zal.7z` o velikosti 46120500 bajtů.

Vysvětlení: Archiv má 46,1 MB a přenos 46,3 MB, přišel 8 minut po něm. Mezi soubory jsou mzdy a personální přehled, takže o dopadu musí vědět vedení.

## Úkol 4c: Co útočník dělal v cloudu

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ClientIP == "198.51.100.23"
| summarize Udalosti = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by UserId, Operation
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky: `tomas.kral` `New-InboxRule` jednou (2. 11. 19:41:05) a `lucie.horakova` `FileDownloaded` 24krát (4. 11. od 11:20:00 do 11:32:39).

Vysvětlení: Druhý kanál úniku: 24 souborů ze SharePointu. Alert přišel v 11:40, tedy až po posledním stažení.

Stejná adresa volala i Microsoft Graph:

```kql
MicrosoftGraphActivityLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where IPAddress == "198.51.100.23"
| summarize Volani = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by UserId, RequestMethod
```

Očekávaný výsledek: 1 řádek: `UserId` `3e6db3ea-d528-5788-95f7-0365cd37ded8`, `GET`, 10 volání, 4. 11. od 12:05:00 do 12:06:48.

Vysvětlení: Stejný identifikátor má Lucie ve sloupci `AccountObjectId` v `CloudAppEvents`. Volání jen četla (GET). Podle `RequestUri` šlo o seznam uživatelů, skupin a rolí.

## Úkol 5: Je útok zastavený?

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-05) .. datetime(2026-11-06))
| where UserPrincipalName in ("tomas.kral@zelenakancelar.example", "lucie.horakova@zelenakancelar.example")
| project TimeGenerated, UserPrincipalName, IPAddress, Location, ResultType
| sort by TimeGenerated asc
```

Očekávaný výsledek: 5 řádků: dva neúspěšné pokusy o Luciin účet ze Singapuru (07:50:12 a 07:51:40), pak úspěšná přihlášení z firemní adresy `192.0.2.10`: Tomáš 09:13:47, Lucie 10:00:33 a Tomáš 12:03:43.

Vysvětlení: Reset Luciina hesla zabral. O Tomášově účtu ve frontě žádný zásah zapsaný není a data ukazují jen to, že ho 5. 11. někdo z firmy normálně používá. Heslo, které útočník uhodl, nejspíš pořád platí.

```kql
SecurityEvent
| where TimeGenerated between (datetime(2026-11-05) .. datetime(2026-11-06))
| where WorkstationName =~ "zk-nb-07"
| project TimeGenerated, Computer, EventID, TargetUserName, IpAddress
| sort by TimeGenerated asc
```

Očekávaný výsledek: 2 řádky pro `lucie.horakova` z `10.20.1.17`: 08:38:18 odhlášení (4634) na `ZK-SRV-DC01` a 09:49:03 přihlášení (4624) na `ZK-SRV-FILE01`.

Vysvětlení: Napadený notebook je dál v síti a dosáhne na souborový server. Izolace neproběhla. Nové Luciino heslo se navíc zadává na notebooku, kterému nemůžeš věřit, proto bude potřeba další reset z čistého zařízení.

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation contains "InboxRule"
| project TimeGenerated, Operation, UserId, ClientIP, OfficeObjectId
| sort by TimeGenerated asc
```

Očekávaný výsledek: 2 řádky: `New-InboxRule` s názvem `.` u `tomas.kral` z `198.51.100.23` (2. 11. 19:41:05) a `New-InboxRule` `Newslettery` u `hana.ruzickova` z firemní adresy `192.0.2.10` (4. 11. 09:22:10).

Vysvětlení: Smazání pravidla v datech není, takže Tomášovo pravidlo ve schránce nejspíš pořád běží. Hanino je běžné třídění newsletterů.
