# Lab 09: rozpracované dotazy

Startovní soubor k úkolům z [README.md](README.md). Místo `____` doplň hodnotu, sloupec nebo funkci. Dokud v dotazu nějaké `____` zbývá, skončí chybou. Pod každý dotaz si zapiš nález.

## Úkol 1a: Přehled alertů

```text
let Dukazy = AlertEvidence
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | summarize Dukazu = count() by ____;
AlertInfo
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| join kind=leftouter Dukazy on ____
| extend Poradi = case(Severity == "High", 1, Severity == "____", 2, Severity == "____", 3, 4)
| sort by Poradi asc, Timestamp asc
| project Timestamp, Severity, Title, Category, Dukazu, AlertId
```

Sedí počet a závažnosti s `incident.json`?

## Úkol 1b: Entity ve více alertech

```text
AlertEvidence
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| extend Hodnoty = pack_array(AccountUpn, ____, ____)
| mv-expand Entita = Hodnoty to typeof(string)
| where isnotempty(Entita)
| summarize Alertu = dcount(____), Nazvy = make_set(Title) by Entita
| where Alertu > 1
| sort by Entita asc
```

Která entita spojuje dva různé incidenty?

## Úkol 2a: Uspěl password spray?

```text
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where IPAddress == "____"
| summarize Pokusu = count(), Uctu = dcount(UserPrincipalName), Uspesnych = countif(ResultType == "____"), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated)
```

Platí komentář noční směny?

Kdo se přihlásil? Napiš druhý dotaz celý:

```text

```

## Úkol 2b: Kdo přišel ze společné adresy

```text
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where IPAddress == "____"
| project TimeGenerated, UserPrincipalName, ResultType, AuthenticationRequirement, AppDisplayName
| sort by TimeGenerated asc
```

Patří incidenty 4101 a 4103 k sobě? Důkaz:

## Úkol 3a: Michal a Berlín

```text
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where UserPrincipalName == "michal.urban@zelenakancelar.example" and ResultType == "0"
| extend Zarizeni = tostring(DeviceDetail.____)
| summarize Pocet = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by IPAddress, Location, ____, Zarizeni
| sort by Prvni asc
```

Nález:

## Úkol 3b: Stopy programu na zk-nb-12

Napiš dotaz celý. Hledej `lista-prohlizece` v `DeviceProcessEvents` a `DeviceFileEvents`:

```text

```

Nález:

## Úkol 3c: Eva a podvodná faktura

```text
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Vsech = count(), ProEvu = countif(RecipientEmailAddress == "____"), PodvodnychPrijemcu = dcountif(RecipientEmailAddress, SenderFromDomain == "____"), PodvodnychDorucenych = countif(SenderFromDomain == "____" and DeliveryAction == "Delivered")
```

Víš, kterou zprávu Eva nahlásila?

## Úkol 4a: Zařízení, na které žádný alert neukazuje

```text
let ZarizeniVAlertech = AlertEvidence
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where isnotempty(DeviceName)
    | distinct DeviceName;
DeviceLogonEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where isnotempty(RemoteDeviceName)
| join kind=____ ZarizeniVAlertech on DeviceName
| summarize Uspech = countif(ActionType == "LogonSuccess"), Selhani = countif(ActionType == "____"), Poprve = min(Timestamp) by AccountName, RemoteDeviceName, DeviceName
| sort by Poprve asc
```

Který řádek je útok a který práce správce?

## Úkol 4b: Kolik dat odešlo

```text
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DestinationIP == "____"
| summarize Spojeni = count(), Odeslano = sum(____), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by SourceIP
| extend MB = round(Odeslano / 1000000.0, 1)
| sort by Odeslano desc
```

Nález:

## Úkol 4c: Co útočník dělal v cloudu

Napiš dotaz celý nad `OfficeActivity`: adresa `198.51.100.23`, seskup podle `UserId` a `Operation`, spočítej události a první a poslední čas:

```text

```

Nález:

## Úkol 5: Je útok zastavený?

```text
SigninLogs
| where TimeGenerated between (datetime(____) .. datetime(2026-11-06))
| where UserPrincipalName in ("tomas.kral@zelenakancelar.example", "____")
| project TimeGenerated, UserPrincipalName, IPAddress, Location, ResultType
| sort by TimeGenerated asc
```

```text
SecurityEvent
| where TimeGenerated between (datetime(2026-11-05) .. datetime(2026-11-06))
| where WorkstationName =~ "____"
| project TimeGenerated, Computer, EventID, TargetUserName, IpAddress
| sort by TimeGenerated asc
```

```text
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation contains "____"
| project TimeGenerated, Operation, UserId, ClientIP, OfficeObjectId
| sort by TimeGenerated asc
```

Co ještě není hotové:
