# Lab 12: řešení dotazů

Pozor, tady je celé řešení. Časy jsou v UTC. Vyplněné formuláře: [hypotezy.md](hypotezy.md), [zalozky.md](zalozky.md), [navrh-uloh.md](navrh-uloh.md).

Bloky označené `kql online` pískoviště ve hře nespustí. U každého je napsáno, kam patří.

## Úkol 1a: H1, baseline veřejných adres

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RemoteIPType == "Public"
| summarize Spojeni = count(), Zarizeni = dcount(DeviceId) by RemoteIP, InitiatingProcessFileName
| sort by Zarizeni asc, Spojeni desc, RemoteIP asc
```

Očekávaný výsledek: 6 řádků, dohromady 48 spojení.

| RemoteIP | InitiatingProcessFileName | Spojeni | Zarizeni |
|---|---|---:|---:|
| 203.0.113.145 | powershell.exe | 10 | 1 |
| 203.0.113.145 | curl.exe | 1 | 1 |
| 192.0.2.140 | outlook.exe | 7 | 6 |
| 192.0.2.142 | msedge.exe | 10 | 7 |
| 192.0.2.143 | msedge.exe | 11 | 8 |
| 192.0.2.141 | ms-teams.exe | 9 | 8 |

Běžná adresa má víc zařízení a program, který do kanceláře patří. Samotný počet spojení nic neprozradí: `203.0.113.145` jich má přes PowerShell 10, stejně jako papírnictví na `192.0.2.142`. Rozdíl je v tom, že za prvními stojí jediný stroj.

## Úkol 1b: H1, rytmus

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RemoteIPType == "Public"
| summarize Spojeni = count(), Prvni = min(Timestamp), Posledni = max(Timestamp), Pulhodin = dcount(bin(Timestamp, 30m)) by DeviceName, RemoteIP
| where Spojeni >= 5
| extend PrumerMinut = round(datetime_diff("second", Posledni, Prvni) / 60.0 / (Spojeni - 1), 1)
```

Očekávaný výsledek: 1 řádek: `zk-nb-07.zelenakancelar.example` a `203.0.113.145`, 10 spojení od 2026-11-03 08:42:18 do 13:12:05, 10 různých půlhodin, průměrně 30 minut.

Mezi prvním a posledním spojením je 16 187 sekund a devět mezer. Člověk takhle web nenavštěvuje, stroj ano. Žádná jiná dvojice nemá víc než 3 spojení, takže práh 5 nic nevynechal.

Pravidelnost sama ale není důkaz útoku. Stejně se chová i kontrola aktualizací. Proto následuje krok 1c.

Přesnější pohled dá funkce `prev()`, která sáhne na předchozí řádek. Pískoviště ji neumí, spusť dotaz v Azure Data Exploreru pod blokem `let DeviceNetworkEvents`:

```kql online
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RemoteIP == "203.0.113.145" and DeviceName startswith "zk-nb-07"
| sort by Timestamp asc
| extend Mezera = datetime_diff("second", Timestamp, prev(Timestamp))
| summarize Mezer = countif(isnotnull(Mezera)), Nejkratsi = min(Mezera), Nejdelsi = max(Mezera)
```

Očekávaný výsledek: 1 řádek: 9 mezer, nejkratší 1790 s, nejdelší 1806 s.

Rozptyl je jen 16 sekund na půlhodinový interval.

## Úkol 1c: H1, porovnání s indikátory

```kql
let Indikatory = ThreatIntelIndicators
| where ObservableKey == "ipv4-addr:value"
| project RemoteIP = ObservableValue, Confidence, IsActive, ValidUntil, Tags;
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Spojeni = count(), Zarizeni = dcount(DeviceId) by RemoteIP
| join kind=inner Indikatory on RemoteIP
| project RemoteIP, Spojeni, Zarizeni, Confidence, IsActive, ValidUntil, Tags
| sort by Confidence desc
```

Očekávaný výsledek: 2 řádky.

| RemoteIP | Spojeni | Zarizeni | Confidence | IsActive | ValidUntil | Tags |
|---|---:|---:|---:|---|---|---|
| 203.0.113.145 | 11 | 2 | 90 | true | 2026-12-31 | c2 |
| 192.0.2.143 | 11 | 8 | 30 | false | 2026-10-31 | expired |

Nález je jen první. Druhý indikátor vypršel dřív, než data začínají, má nízkou jistotu a na adresu chodí osm zařízení běžným prohlížečem (`www.pocasi.example`). Shoda s indikátorem je začátek otázky, ne odpověď.

Všimni si čísla 2 ve sloupci `Zarizeni`. S řídicím serverem mluví ještě jeden stroj, vrátíme se k němu v H3 a v úkolu 4.

## Úkol 2a: H2, baseline přihlášení podle země

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType == "0"
| summarize Prihlaseni = count(), Uctu = dcount(UserPrincipalName), BezMFA = countif(AuthenticationRequirement == "singleFactorAuthentication") by Location
| sort by Prihlaseni desc
```

Očekávaný výsledek: 4 řádky, dohromady 99 úspěšných přihlášení.

| Location | Prihlaseni | Uctu | BezMFA |
|---|---:|---:|---:|
| CZ | 93 | 16 | 75 |
| DE | 3 | 1 | 0 |
| SG | 2 | 2 | 2 |
| NL | 1 | 1 | 1 |

Běžné je Česko. Zahraničí tvoří 6 přihlášení z 99, to už projdeš ručně.

## Úkol 2b: H2, úspěšná přihlášení mimo CZ

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType == "0" and Location != "CZ"
| summarize Prihlaseni = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated), Overeni = make_set(AuthenticationRequirement) by UserPrincipalName, IPAddress, Location
| sort by Prvni asc
```

Očekávaný výsledek: 4 řádky.

| UserPrincipalName | IPAddress | Location | Prihlaseni | Prvni | Overeni |
|---|---|---|---:|---|---|
| tomas.kral@… | 203.0.113.77 | NL | 1 | 2026-11-02 02:36:53 | singleFactorAuthentication |
| tomas.kral@… | 198.51.100.23 | SG | 1 | 2026-11-02 19:32:18 | singleFactorAuthentication |
| michal.urban@… | 192.0.2.88 | DE | 3 | 2026-11-03 07:55:00 | multiFactorAuthentication |
| lucie.horakova@… | 198.51.100.23 | SG | 1 | 2026-11-04 11:02:33 | singleFactorAuthentication |

Michal Urban má nevinné vysvětlení: jedna adresa, 3. a 4. listopadu, pokaždé MFA. Tak vypadá služební cesta. Data ji ale jen naznačují, v práci by sis ji u něj ověřil.

Tomáš Král se ten samý den hlásil z Česka ještě ve 14:02:53 a ze Singapuru v 19:32:18. Za pět a půl hodiny se tam nedostane.

## Úkol 2c: H2, úspěšná přihlášení bez MFA podle adresy

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType == "0" and AuthenticationRequirement == "singleFactorAuthentication"
| summarize Prihlaseni = count() by IPAddress, Location
| sort by Prihlaseni desc
```

Očekávaný výsledek: 4 řádky, dohromady 78 přihlášení: `192.0.2.10` 57, `192.0.2.20` 18, `198.51.100.23` 2, `203.0.113.77` 1.

Zkratka „bez MFA znamená útok“ selhala. Z kanceláří se tak hlásí všichni, celkem 75krát. Stopa začne fungovat, až k ní přidáš baseline: mimo kanceláře je MFA pravidlem.

## Úkol 2d: H2, bez MFA a zároveň mimo kanceláře

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType == "0" and AuthenticationRequirement == "singleFactorAuthentication"
| where IPAddress !in ("192.0.2.10", "192.0.2.20")
| project TimeGenerated, UserPrincipalName, IPAddress, Location, AppDisplayName, ClientAppUsed
| sort by TimeGenerated asc
```

Očekávaný výsledek: 3 řádky: tomas.kral z NL (2026-11-02 02:36:53, *Other clients*), tomas.kral ze SG (2026-11-02 19:32:18, *Browser*) a lucie.horakova ze SG (2026-11-04 11:02:33, *Browser*).

Dvě slabé stopy dohromady vybraly z 99 přihlášení tři a Michal Urban odpadl sám. Tenhle dotaz je dobrý kandidát na pravidlo.

## Úkol 2e: H2, co se dělo ze společné adresy

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ClientIP == "198.51.100.23"
| summarize Udalosti = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by UserId, Operation
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky: tomas.kral `New-InboxRule` 1× (2026-11-02 19:41:05) a lucie.horakova `FileDownloaded` 24× (2026-11-04 11:20:00 až 11:32:39).

Jedna cizí adresa ovládá dva účty. Tomášovi přibylo pravidlo schránky devět minut po přihlášení, z účtu Lucie se za necelých 13 minut stáhlo 24 souborů. Tohle už služební cesta nevysvětlí.

## Úkol 3a: H3, baseline odeslaných bajtů

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DeviceAction == "allow" and SourceIP startswith "10.20."
| summarize Spojeni = count(), Median = percentile(SentBytes, 50), P95 = percentile(SentBytes, 95), Nejvic = max(SentBytes)
```

Očekávaný výsledek: 1 řádek: 47 spojení, medián 38 913 B, 95. percentil 86 841 B, maximum 46 310 244 B.

Mezi 95. percentilem a maximem je propast. Průměr by tě zmátl: vyšlo by přes milion bajtů, tedy hodnota, které se žádné běžné spojení ani neblíží.

## Úkol 3b: H3, spojení nad prahem

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DeviceAction == "allow" and SourceIP startswith "10.20."
| where SentBytes > 1000000
| project TimeGenerated, SourceIP, DestinationIP, DestinationPort, SentBytes, Nasobek = round(SentBytes / 38913.0, 1)
```

Očekávaný výsledek: 1 řádek: 2026-11-04 10:40:31, `10.20.0.10` → `203.0.113.145`, port 443, 46 310 244 B, tedy 1190,1násobek mediánu.

Práh 1 MB vychází z baseline: druhé největší spojení má 87 362 B, takže je nad ním víc než desetinásobná rezerva. Cílová adresa je stejná jako v H1, a tím se obě hypotézy spojily.

Šest malých spojení z `10.20.1.17` na tutéž adresu (1 021 až 1 375 B) tenhle dotaz mine. Objem najde krádež dat, ne tiché ozývání. Proto potřebuješ H1 i H3.

## Úkol 3c: H3, kdo a čím data poslal

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RemoteIP == "203.0.113.145"
| summarize Spojeni = count(), Prvni = min(Timestamp) by DeviceName, LocalIP, InitiatingProcessFileName, InitiatingProcessAccountName
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky: `zk-nb-07` (10.20.1.17, powershell.exe, lucie.horakova) 10× od 2026-11-03 08:42:18 a `zk-srv-file01` (10.20.0.10, curl.exe, svc-zaloha) 1× v 2026-11-04 10:40:30.

Firewall zná jen adresu. Jméno stroje, proces a účet doplní až tabulka z Defenderu. Firewall navíc u notebooku zapsal 6 spojení z 10, takže jeden zdroj dat na závěr nestačí.

## Úkol 3d: H3, co se dělo na stejném stroji předtím

```kql
DeviceFileEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DeviceName startswith "zk-srv-file01"
| project Timestamp, ActionType, FileName, FolderPath, FileSize, InitiatingProcessFileName, InitiatingProcessAccountName
| sort by Timestamp asc
```

Očekávaný výsledek: 7 řádků od 2026-11-04 10:20:15 do 10:32:05: šest firemních dokumentů ve složce `C:\ProgramData\zal` a nakonec archiv `zal.7z` o velikosti 46 120 500 B.

Osm minut po vzniku archivu odešlo 46 310 244 B, jen o 189 744 B víc. Velikost i čas sedí. Obsah spojení ale nevidíš, proto piš „téměř jistě odešel archiv“, ne „odešel archiv“.

Nevinné vysvětlení by byla noční záloha: účet se jmenuje `svc-zaloha`. Jenže tahle běžela dopoledne, přes `curl.exe` a na adresu s aktivním indikátorem `c2`.

## Úkol 4: Zařízení, která alerty neviděly

```kql
let VAlertech = AlertEvidence
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where isnotempty(DeviceName)
| distinct DeviceName;
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RemoteIP == "203.0.113.145"
| summarize Spojeni = count(), Prvni = min(Timestamp) by DeviceName
| join kind=leftanti VAlertech on DeviceName
```

Očekávaný výsledek: 1 řádek: `zk-srv-file01.zelenakancelar.example`, 1 spojení, 2026-11-04 10:40:30.

Tohle je hlavní přínos lovu. Alert na řídicí server existuje, ale jen pro `zk-nb-07`. Kdo by řešil jen alerty, vyčistil by notebook a o souborovém serveru by se nedozvěděl.

## Úkol 5a: Souhrn firewallu po hodinách

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Connections = count(), TotalSentBytes = sum(SentBytes) by Hodina = bin(TimeGenerated, 1h), SourceIP, DestinationIP, DeviceAction
| summarize RadkuSouhrnu = count(), PuvodnichRadku = sum(Connections), Odeslano = sum(TotalSentBytes)
```

Očekávaný výsledek: 1 řádek: 59 řádků souhrnu z 67 původních, celkem 48 059 775 B.

Poslední řádek dotazu je jen kontrola, do pravidla nepatří. Součty sedí, nic se neztratilo.

Úspora je malá, protože cvičná data mají skoro každou dvojici adres v hodině jen jednou. Souhrn pomáhá tam, kde se stejná kombinace opakuje. Než pravidlo založíš, spočítej si to na vlastních datech.

Verze do pole **Set summary logic**, bez filtru času, protože okno určuje plán pravidla:

```kql online
CommonSecurityLog
| summarize Connections = count(), TotalSentBytes = sum(SentBytes) by SourceIP, DestinationIP, DeviceAction
```

Očekávaný výsledek: při každém běhu jeden řádek na kombinaci zdroje, cíle a akce za dané okno.

## Úkol 5b: Dotaz nad souhrnem

```kql
let Souhrn = CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Connections = count(), TotalSentBytes = sum(SentBytes) by Hodina = bin(TimeGenerated, 1h), SourceIP, DestinationIP, DeviceAction;
Souhrn
| where DestinationIP == "203.0.113.145"
| summarize RadkuSouhrnu = count(), Spojeni = sum(Connections), Odeslano = sum(TotalSentBytes) by SourceIP
| sort by SourceIP asc
```

Očekávaný výsledek: 2 řádky.

| SourceIP | RadkuSouhrnu | Spojeni | Odeslano |
|---|---:|---:|---:|
| 10.20.0.10 | 1 | 1 | 46310244 |
| 10.20.1.17 | 4 | 6 | 7122 |

`count()` nad souhrnem vrátí 4, skutečných spojení je 6. V hodinách 9 a 10 se totiž dvě spojení slila do jednoho řádku. Ze stejného důvodu ze souhrnu nevyčteš půlhodinový rytmus z H1.

## Úkol 6a: Baseline zemí pro KQL job

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ResultType == "0"
| summarize Prihlaseni = count(), BezMFA = countif(AuthenticationRequirement == "singleFactorAuthentication"), PrvniVyskyt = min(TimeGenerated), PosledniVyskyt = max(TimeGenerated) by UserPrincipalName, Location
| sort by Prihlaseni asc, UserPrincipalName asc
```

Očekávaný výsledek: 20 řádků: 16 účtů s Českem a čtyři zahraniční kombinace (tomas.kral NL a SG, lucie.horakova SG, michal.urban DE).

Kontrola: součet `Prihlaseni` je 99 a součet `BezMFA` 78, stejně jako v úkolech 2a a 2c.

Verze pro portál, **Data lake exploration > Jobs > Create job**:

```kql online
SigninLogs
| where TimeGenerated between (ago(180d) .. now() - 15m)
| where ResultType == "0"
| summarize Prihlaseni = count(), BezMFA = countif(AuthenticationRequirement == "singleFactorAuthentication"), PrvniVyskyt = min(TimeGenerated), PosledniVyskyt = max(TimeGenerated) by UserPrincipalName, Location
```

Očekávaný výsledek: jeden řádek na každou kombinaci účtu a země za půl roku. Ve cvičném prostředí ho neuvidíš, dotaz potřebuje ostrý tenant.

## Úkol 6b: Co je nové proti historii

```kql
let Historie = SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-04))
| where ResultType == "0"
| distinct UserPrincipalName, Location;
SigninLogs
| where TimeGenerated between (datetime(2026-11-04) .. datetime(2026-11-06))
| where ResultType == "0"
| summarize Prihlaseni = count(), Prvni = min(TimeGenerated) by UserPrincipalName, Location
| join kind=leftanti Historie on UserPrincipalName, Location
```

Očekávaný výsledek: 1 řádek: lucie.horakova@zelenakancelar.example, SG, 1 přihlášení, 2026-11-04 11:02:33.

Dotaz našel Lucii bez jediného prahu. Tomáš chybí, protože útočník se jeho účtem hlásil už 2. listopadu, a stal se tak součástí historie. Říká se tomu **otrávená baseline**: co bylo v měřeném období špatně, to pak vypadá normálně.

Poučení: ber delší období, které končí před podezřelými událostmi, a podívej se i na samotnou baseline. Kombinace s jediným výskytem bez MFA si zaslouží kontrolu, i když je „známá“.
