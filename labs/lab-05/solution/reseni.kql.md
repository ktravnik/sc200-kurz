# Lab 05: řešení dotazů

Pozor, tady je celé řešení. Časy jsou v UTC. Vyplněné nastavení je v [navrh-pravidla.md](navrh-pravidla.md), tabulka v [pokryti.md](pokryti.md).

Bloky označené `kql online` jsou verze pro **Advanced hunting v portálu**. Používají `ReportId` a další dokumentované sloupce, které cvičná data nemají. V pískovišti ani v Azure Data Exploreru je proto nespustíš.

## Úkol 1: Lovecký dotaz

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where FileName =~ "powershell.exe"
| summarize Pocet = count(), Zarizeni = dcount(DeviceId), Kodovanych = countif(ProcessCommandLine has "EncodedCommand") by InitiatingProcessFileName
| sort by Pocet desc, InitiatingProcessFileName asc
```

Očekávaný výsledek: 3 řádky, dohromady 9 spuštění a 5 kódovaných.

| InitiatingProcessFileName | Pocet | Zarizeni | Kodovanych |
|---|---:|---:|---:|
| cmd.exe | 4 | 1 | 0 |
| zk-sprava.exe | 4 | 4 | 4 |
| winword.exe | 1 | 1 | 1 |

Kódovaný příkaz jako základ pravidla nestačí. Čtyři z pěti nálezů patří `zk-sprava.exe`, tedy běžné správě zařízení, a pravidlo by budilo analytika kvůli ní. Neobvyklý je rodič: Word nemá důvod spouštět PowerShell.

Lákavá zkratka je nechat `EncodedCommand` a vyloučit `zk-sprava.exe`. Stačilo by ale, aby útočník svůj program pojmenoval stejně, a pravidlo by mlčelo.

## Úkol 2: Pravidlo A

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where InitiatingProcessFileName in~ ("winword.exe", "excel.exe", "powerpnt.exe", "outlook.exe")
| where FileName in~ ("powershell.exe", "cmd.exe")
| project Timestamp, DeviceId, DeviceName, AccountName, AccountUpn, FileName, ProcessCommandLine, InitiatingProcessFileName, InitiatingProcessCommandLine
```

Očekávaný výsledek: 1 řádek: 2026-11-03 08:41:07, `zk-nb-07.zelenakancelar.example` (`DeviceId` bebbb067539392b2), lucie.horakova, `powershell.exe` spuštěný z `winword.exe` s dokumentem `faktura-2026-1187.docm`.

Programy Office v datech spustily celkem 15 procesů. Zbylých 14 je `splwow64.exe` a ty druhý filtr vyřadí. Seznam programů je výchozí bod, v ostrém provozu ho rozšíříš podle toho, co ve firmě běží.

### Verze pro portál

```kql online
DeviceProcessEvents
| where InitiatingProcessFileName in~ ("winword.exe", "excel.exe", "powerpnt.exe", "outlook.exe")
| where FileName in~ ("powershell.exe", "cmd.exe")
| project Timestamp, ReportId, DeviceId, DeviceName, AccountName, AccountUpn, AccountSid, AccountObjectId, FileName, ProcessCommandLine, InitiatingProcessFileName, InitiatingProcessCommandLine
```

Očekávaný výsledek: stejná logika jako cvičná verze, navíc `ReportId`, `AccountSid` a `AccountObjectId`; počet řádků závisí na datech tvého tenantu.

Změnily se tři věci: zmizel filtr času, přibyl `ReportId` a identifikátory účtu pro případné akce. Dotaz čte jedinou tabulku, nemá `join`, `union` ani komentář, takže je kandidátem na Continuous (NRT). Konečné slovo má portál, který ověří i podporu jednotlivých operátorů.

## Úkol 3: Pravidlo B

### Proč dotaz s prahem 5 mlčí

```kql
DeviceLogonEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ActionType == "LogonFailed"
| summarize FailedCount = count() by AccountName, DeviceName
| sort by FailedCount desc, AccountName asc
```

Očekávaný výsledek: 3 řádky: `svc-zaloha` na `zk-srv-file01` (4), `filip.marek` na `zk-nb-12` (1), `katerina.vesela` na `zk-nb-08` (1).

Práh „více než 5“ je příklad z dokumentace, ne doporučená hodnota. V těchto datech je nejvyšší počet 4, proto dotaz ze zadání vrátí 0 řádků. Práh **3 a více** leží mezi překlepem (1) a útokem (4).

Všimni si, že `SecurityEvent` má k témuž útoku 16 událostí 4625, kdežto `DeviceLogonEvents` jen 4. Práh proto nikdy nepřenášej mezi tabulkami bez měření.

### Hotový dotaz

```kql
DeviceLogonEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ActionType == "LogonFailed"
| summarize FailedCount = count(), arg_max(Timestamp, RemoteDeviceName, RemoteIP) by DeviceId, DeviceName, AccountName
| where FailedCount >= 3
```

Očekávaný výsledek: 1 řádek: `zk-srv-file01.zelenakancelar.example` (`DeviceId` bc86e5a34a92bd66), účet `svc-zaloha`, `FailedCount` 4, `Timestamp` 2026-11-04 09:55:36, `RemoteDeviceName` zk-nb-07, `RemoteIP` 10.20.1.17.

Původní `summarize` nechal jen účet, název zařízení a počet. Zmizely `Timestamp` a `DeviceId` (a v portálu `ReportId`). `DeviceId` se vrátil za `by`, zbytek přes `arg_max` z poslední události.

**Cíl** je server `zk-srv-file01`, **zdroj** je notebook `zk-nb-07`. `DeviceId` patří cíli. Na to narazíš v úkolu 5.

### Verze pro portál

```kql online
DeviceLogonEvents
| where ActionType == "LogonFailed"
| summarize FailedCount = count(), arg_max(Timestamp, ReportId, AccountSid, RemoteDeviceName, RemoteIP) by DeviceId, DeviceName, AccountName
| where FailedCount >= 3
```

Očekávaný výsledek: stejná logika jako cvičná verze, navíc `ReportId` a `AccountSid`; počet řádků závisí na datech tvého tenantu.

`Timestamp` i `ReportId` musí pocházet ze stejné události, proto jsou v jednom `arg_max`. V cvičné verzi se počítá za čtyři dny, v portálu za lookback, tedy při hodinové frekvenci za 4 hodiny.

## Úkol 4: Frekvence a lookback

```kql
let frekvence = 1h;
let lookback = 4h;
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where InitiatingProcessFileName =~ "winword.exe" and FileName =~ "powershell.exe"
| extend Beh = range(bin(Timestamp, frekvence) + frekvence, bin(Timestamp, frekvence) + lookback, frekvence)
| mv-expand Beh to typeof(datetime)
| project Timestamp, DeviceName, Beh
| sort by Beh asc
```

Očekávaný výsledek: 4 řádky pro `zk-nb-07`, `Beh` je 3. 11. 09:00, 10:00, 11:00 a 12:00.

**Běhy a alerty.** Událost uvidí čtyři běhy, alert vznikne jeden. Entity, custom details i dynamické texty jsou pokaždé stejné, takže je služba spojí. Kdyby byl mezi custom details počet pokusů a ten mezi běhy narostl, údaje by se lišily a sloučení by nenastalo. U pravidla B proto `FailedCount` do custom details nedáváme.

**Nejhorší zpoždění.** Začátek běhů si nevybereš, počítej tedy s celým intervalem:

| Frequency | Nejpozdější běh po události 08:41:07 | Co mezitím útočník stihl |
|---|---|---|
| Every hour | 09:41:07 | průzkum v 09:05 |
| Every 3 hours | 11:41:07 | totéž a šest spojení na řídicí server |
| Every 12 hours | 20:41:07 | totéž, všech deset spojení z notebooku |
| Every 24 hours | 4. 11. 08:41:07 | totéž; hádání hesla k serveru začalo v 09:48 |

Je to zjednodušený výpočet bez zpoždění dat a zpracování. Při běhu v celou hodinu by první přišel v 09:00, tedy pět minut před průzkumem. Spoléhat se na to nedá.

**Volba:** A reaguje na jedinou událost, patří mu **Continuous (NRT)**. B potřebuje pokusy za delší dobu sečíst, proto **Every hour** s lookbackem 4 hodiny. Útok trval podle `DeviceLogonEvents` necelých 8 minut, do okna se vejde celý.

## Úkol 6: Pravidlo C

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where FileName in~ ("whoami.exe", "net.exe", "nltest.exe")
| summarize Nastroju = dcount(FileName), Nastroje = make_set(FileName), arg_max(Timestamp, AccountName, AccountUpn, InitiatingProcessFileName) by DeviceId, DeviceName
| where Nastroju >= 3
```

Očekávaný výsledek: 1 řádek: `zk-nb-07.zelenakancelar.example`, `Nastroju` 3 (whoami.exe, net.exe, nltest.exe), `Timestamp` 2026-11-03 09:06:30, lucie.horakova, rodič `powershell.exe`.

Jednotlivě mohou být tyhle nástroje správa sítě. Tři různé na jednom počítači během 80 sekund už vypadají jako průzkum. `Timestamp` patří poslednímu z nich, začátek byl v 09:05:10. Všechny tři navíc spustil stejný PowerShell, který předtím otevřel Word.

### Verze pro portál

```kql online
DeviceProcessEvents
| where FileName in~ ("whoami.exe", "net.exe", "nltest.exe")
| summarize Nastroju = dcount(FileName), Nastroje = make_set(FileName), arg_max(Timestamp, ReportId, AccountName, AccountUpn, InitiatingProcessFileName) by DeviceId, DeviceName
| where Nastroju >= 3
```

Očekávaný výsledek: stejná logika jako cvičná verze, navíc `ReportId`; počet řádků závisí na datech tvého tenantu.

I tohle pravidlo počítá za okno, proto **Every hour**. Lookback 4 hodiny zároveň říká, jak daleko od sebe smějí nástroje být.

## Úkol 7: Techniky v existujících alertech

```kql
AlertInfo
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| extend Pole = parse_json(AttackTechniques)
| mv-expand Technika = Pole to typeof(string)
| where Technika != ""
| project Timestamp, Title, Severity, Technika
| sort by Timestamp asc
```

Očekávaný výsledek: 5 řádků; tři z osmi alertů techniku nemají.

| Timestamp | Title | Severity | Technika |
|---|---|---|---|
| 2026-11-02 02:58:00 | Password Spray | High | Password Spraying (T1110.003) |
| 2026-11-02 19:45:00 | Suspicious inbox manipulation rule | Medium | Email Hiding Rules (T1564.008) |
| 2026-11-03 08:52:00 | Suspicious PowerShell command line | High | PowerShell (T1059.001) |
| 2026-11-03 09:10:00 | Connection to a custom network indicator | High | Web Protocols (T1071.001) |
| 2026-11-04 11:40:00 | Mass download by a single user | Medium | Sharepoint (T1213.002) |

Mezi 3. 11. 09:10 a 4. 11. 11:40 žádný z nich nepřišel. Přitom právě tehdy útočník hádal heslo, přešel na server a odeslal data.

## Úkol 8: Kontrola pravidel A, B a C

```kql
let PravidloA = DeviceProcessEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where InitiatingProcessFileName in~ ("winword.exe", "excel.exe", "powerpnt.exe", "outlook.exe")
    | where FileName in~ ("powershell.exe", "cmd.exe")
    | project Timestamp, DeviceName
    | extend Pravidlo = "A";
let PravidloB = DeviceLogonEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where ActionType == "LogonFailed"
    | summarize FailedCount = count(), Timestamp = max(Timestamp) by DeviceName, AccountName
    | where FailedCount >= 3
    | project Timestamp, DeviceName
    | extend Pravidlo = "B";
let PravidloC = DeviceProcessEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where FileName in~ ("whoami.exe", "net.exe", "nltest.exe")
    | summarize Nastroju = dcount(FileName), Timestamp = max(Timestamp) by DeviceName
    | where Nastroju >= 3
    | project Timestamp, DeviceName
    | extend Pravidlo = "C";
union PravidloA, PravidloB, PravidloC
| project Pravidlo, Timestamp, DeviceName
| sort by Pravidlo asc
```

Očekávaný výsledek: 3 řádky: A `zk-nb-07` (3. 11. 08:41:07), B `zk-srv-file01` (4. 11. 09:55:36), C `zk-nb-07` (3. 11. 09:06:30).

Každé pravidlo má jeden zásah a žádný falešný poplach. Čtyři dny malé firmy jsou ale krátký vzorek. Skutečnou zkouškou bude první běh nad 30 dny.

## Bonus: Pravidlo D

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DeviceName startswith "zk-srv" and RemoteIPType == "Public"
| project Timestamp, DeviceId, DeviceName, RemoteIP, RemotePort, InitiatingProcessFileName, InitiatingProcessAccountName
```

Očekávaný výsledek: 1 řádek: 2026-11-04 10:40:30, `zk-srv-file01.zelenakancelar.example`, 203.0.113.145, port 443, `curl.exe`, účet `svc-zaloha`.

Na stejnou adresu se den předtím pravidelně hlásil notebook `zk-nb-07`. Data tedy odešla kanálem, kterým útočník stroje řídí: taktika Exfiltration, technika T1041. V jiné firmě servery ven chodí běžně, například pro aktualizace, a pravidlo by potřebovalo seznam výjimek. Do portálové verze doplň `ReportId` a smaž filtr času.
