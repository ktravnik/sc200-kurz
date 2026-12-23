# Lab 08: řešení dotazů

Pozor, tady je celé řešení. Vyplněný návrh s důvody je v [navrh.md](navrh.md), čísla po tabulkách v [navrh.csv](navrh.csv). Časy jsou v UTC.

Objemy v `tabulky.csv` jsou smyšlené. 1 GB je tu 10⁹ bajtů, tedy 1000 MB, stejně jako v účtování Sentinelu. Měsíc počítáme jako 30 dnů.

## Úkol 2: Dnešní stav

Všech deset tabulek je v Analytics s retencí 365 / 365 dnů.

```kql
let Dnes = datatable(Tabulka:string, MBzaDen:real, UctovanyIngest:bool)[
"SigninLogs", 1200.0, true,
"SecurityEvent", 4200.0, true,
"CommonSecurityLog", 18000.0, true,
"Syslog", 2400.0, true,
"OfficeActivity", 900.0, false,
"MicrosoftGraphActivityLogs", 3600.0, true,
"ThreatIntelIndicators", 60.0, true,
"EmailEvents", 600.0, true,
"DeviceNetworkEvents", 6000.0, true,
"DeviceProcessEvents", 4800.0, true
];
Dnes
| extend GBzaDen = MBzaDen / 1000.0
| summarize IngestAnalytics = round(sum(GBzaDen) * 30, 2), Uctovany = round(sumif(GBzaDen, UctovanyIngest) * 30, 2), AnalyticsNad90 = round(sum(GBzaDen) * (365 - 90), 2)
```

Očekávaný výsledek: 1 řádek: `IngestAnalytics` 1252.8, `Uctovany` 1225.8, `AnalyticsNad90` 11484.

- Denně přiteče 41,76 GB, za 30 dnů 1252,8 GB. Rozdíl 27 GB mezi oběma čísly je `OfficeActivity`, jejíž ingest se neúčtuje.
- 11 484 GB je objem starší než 90 dnů, který leží v rychlé vrstvě. Jen za prvních 90 dnů se uložení neplatí.
- Total se rovná Analytics, takže za kopii v lake se neplatí nic navíc.

## Úkol 3: Můj návrh po tabulkách

```kql
let Navrh = datatable(Tabulka:string, MBzaDen:real, UctovanyIngest:bool, Vrstva:string, Analytics:long, Total:long)[
"SigninLogs", 1200.0, true, "Analytics", 90, 365,
"SecurityEvent", 4200.0, true, "Analytics", 90, 180,
"CommonSecurityLog", 18000.0, true, "Lake", 0, 730,
"Syslog", 2400.0, true, "Analytics", 90, 90,
"OfficeActivity", 900.0, false, "Analytics", 90, 365,
"MicrosoftGraphActivityLogs", 3600.0, true, "Lake", 0, 180,
"ThreatIntelIndicators", 60.0, true, "Analytics", 90, 90,
"EmailEvents", 600.0, true, "Analytics", 90, 90,
"DeviceNetworkEvents", 6000.0, true, "XDR", 30, 30,
"DeviceProcessEvents", 4800.0, true, "Lake", 0, 365
];
Navrh
| extend GBzaDen = MBzaDen / 1000.0
| extend IngestAnalytics = iff(Vrstva == "Analytics", GBzaDen * 30, 0.0)
| extend IngestLake = iff(Vrstva == "Lake", GBzaDen * 30, 0.0)
| extend JenLake = iff(Vrstva == "XDR", 0.0, GBzaDen * (Total - Analytics))
| extend JenLakeUctovano = JenLake / 6.0
| project Tabulka, Vrstva, IngestAnalytics = round(IngestAnalytics, 2), IngestLake = round(IngestLake, 2), JenLake = round(JenLake, 2), JenLakeUctovano = round(JenLakeUctovano, 2)
| sort by JenLakeUctovano desc, Tabulka asc
```

Očekávaný výsledek: 10 řádků; nahoře `CommonSecurityLog` (`IngestLake` 540, `JenLake` 13140, `JenLakeUctovano` 2190), pak `DeviceProcessEvents` (292), `MicrosoftGraphActivityLogs` (108), `SecurityEvent` (63), `SigninLogs` (55), `OfficeActivity` (41.25) a čtyři tabulky s nulou.

Ruční kontrola u firewallu: 18 GB × 730 dnů = 13 140 GB, děleno šesti 2190 GB. U `SigninLogs` je to 1,2 GB × (365 − 90) = 330 GB, děleno šesti 55 GB. Prvních 90 dnů se do lake znovu nepočítá, protože kopie ve stejné době je bez příplatku.

Sloupec pro Analytics nad 90 dnů tu chybí záměrně: v návrhu nemá žádná tabulka Analytics retention delší než 90 dnů, vyšly by samé nuly.

## Úkol 3: Součet návrhu

```kql
let Navrh = datatable(Tabulka:string, MBzaDen:real, UctovanyIngest:bool, Vrstva:string, Analytics:long, Total:long)[
"SigninLogs", 1200.0, true, "Analytics", 90, 365,
"SecurityEvent", 4200.0, true, "Analytics", 90, 180,
"CommonSecurityLog", 18000.0, true, "Lake", 0, 730,
"Syslog", 2400.0, true, "Analytics", 90, 90,
"OfficeActivity", 900.0, false, "Analytics", 90, 365,
"MicrosoftGraphActivityLogs", 3600.0, true, "Lake", 0, 180,
"ThreatIntelIndicators", 60.0, true, "Analytics", 90, 90,
"EmailEvents", 600.0, true, "Analytics", 90, 90,
"DeviceNetworkEvents", 6000.0, true, "XDR", 30, 30,
"DeviceProcessEvents", 4800.0, true, "Lake", 0, 365
];
Navrh
| extend GBzaDen = MBzaDen / 1000.0
| extend IngestAnalytics = iff(Vrstva == "Analytics", GBzaDen * 30, 0.0)
| extend IngestLake = iff(Vrstva == "Lake", GBzaDen * 30, 0.0)
| extend JenLake = iff(Vrstva == "XDR", 0.0, GBzaDen * (Total - Analytics))
| summarize IngestAnalytics = round(sum(IngestAnalytics), 2), Uctovany = round(sumif(IngestAnalytics, UctovanyIngest), 2), IngestLake = round(sum(IngestLake), 2), JenLake = round(sum(JenLake), 2), JenLakeUctovano = round(sum(JenLake) / 6.0, 2)
```

Očekávaný výsledek: 1 řádek: `IngestAnalytics` 280.8, `Uctovany` 253.8, `IngestLake` 792, `JenLake` 16495.5, `JenLakeUctovano` 2749.25.

- Ingest do Analytics klesl z 1252,8 na 280,8 GB, tedy o 972 GB (asi o 78 %).
- 792 GB z toho teče jen do lake a 180 GB (`DeviceNetworkEvents`) se do Sentinelu neposílá vůbec. Kontrola: 280,8 + 792 + 180 = 1252,8.
- Objemy uložených dat platí, až se retence celá naplní. U firewallu to bude po dvou letech.
- GB v různých řádcích **nesčítej**. Ingest do Analytics, ingest do lake a uložení v lake mají každý svou sazbu. Kolik se ušetří v penězích, z těchto čísel říct nejde.

## Úkol 4a: Řídicí server ve dvou tabulkách

```kql
union
    (DeviceNetworkEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where RemoteIP == "203.0.113.145"
    | project Cas = Timestamp, Zdroj = "DeviceNetworkEvents"),
    (CommonSecurityLog
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where DestinationIP == "203.0.113.145"
    | project Cas = TimeGenerated, Zdroj = "CommonSecurityLog")
| summarize Spojeni = count(), Prvni = min(Cas), Posledni = max(Cas) by Zdroj
| sort by Spojeni desc
```

Očekávaný výsledek: 2 řádky: `DeviceNetworkEvents` 11 spojení (3. 11. 08:42:18 až 4. 11. 10:40:30) a `CommonSecurityLog` 7 spojení (3. 11. 08:42:19 až 4. 11. 10:40:31).

Spojení na řídicí server vidíš i bez firewallu. Tabulka Defenderu jich má dokonce víc a k tomu název zařízení a proces. Přesun firewallu do lake tedy tuhle stopu nesmaže.

## Úkol 4b: Kolik dat odešlo

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DestinationIP == "203.0.113.145"
| summarize Spojeni = count(), Odeslano = sum(SentBytes) by SourceIP
| sort by Odeslano desc
```

Očekávaný výsledek: 2 řádky: `10.20.0.10` (1 spojení, 46310244 bajtů) a `10.20.1.17` (6 spojení, 7122 bajtů).

Asi 46 MB odešlo ze souborového serveru. Velikost přenosu má jen firewall, `DeviceNetworkEvents` sloupec s počtem bajtů nemá. Při vyšetřování si proto pro objem sáhneš do lake.

## Úkol 4c: Sken portů

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Pokusu = count(), Portu = dcount(DestinationPort), Zahozeno = countif(DeviceAction == "deny"), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by SourceIP
| where Portu >= 5
```

Očekávaný výsledek: 1 řádek: `203.0.113.77`, `Pokusu` 8, `Portu` 8, `Zahozeno` 6, od 2. 11. 01:55:00 do 01:55:49.

Tohle je skutečná cena přesunu. Sken vidí jen firewall a pravidlo nad tabulkou v Data Lake tier běžet nemůže. Stejná adresa se ale o 15 minut později objeví v `SigninLogs` (password spray) a v 03:05 v `Syslog` (SSH). Obě tabulky v Analytics zůstávají, takže útok zachytíš, jen o něco později.

## Úkol 5: Firewall zpátky v Analytics

Kdyby SOC chtěl nad firewallem pravidlo na sken portů, změní se řádek na `"CommonSecurityLog", 18000.0, true, "Analytics", 90, 730`.

```kql
let GBzaDen = 18.0;
print IngestAnalytics = GBzaDen * 30, JenLake = GBzaDen * (730 - 90), JenLakeUctovano = GBzaDen * (730 - 90) / 6.0
```

Očekávaný výsledek: 1 řádek: `IngestAnalytics` 540, `JenLake` 11520, `JenLakeUctovano` 1920.

Celkový ingest do Analytics by stoupl z 280,8 na 820,8 GB za 30 dnů, tedy skoro na trojnásobek. Dva roky splní obě varianty. Rozhoduje, jestli pravidlo za 540 GB měsíčně v Analytics stojí. Mezicesta je KQL job, který nad lake podle plánu spočítá souhrn a zapíše ho do Analytics. Nejde ale o detekci v reálném čase.

## Nepovinné: skutečné objemy ve workspace

Dotaz je z dokumentace Microsoftu, jen bez grafu. Funguje pouze ve workspace se Sentinelem, cvičná data tabulku `Usage` nemají.

```kql online
Usage
| where StartTime >= startofday(ago(31d)) and EndTime < startofday(now())
| where IsBillable == true
| summarize BillableDataGB = sum(Quantity) / 1000. by DataType
| sort by BillableDataGB desc
```

Očekávaný výsledek: jeden řádek na každou účtovanou tabulku za posledních 31 celých dnů, čísla závisejí na tvém workspace.

Tady je `ago()` v pořádku, protože se ptáš na živá data. `Quantity` je v MB, dělení tisícem dává GB. Tabulky s ingestem zdarma vyřadí podmínka `IsBillable == true`.
