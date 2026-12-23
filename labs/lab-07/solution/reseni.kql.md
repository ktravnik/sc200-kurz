# Řešení labu 07: dotazy

Otevři až po vlastním pokusu. Tvůj dotaz může vypadat jinak, důležitý je výsledek a vysvětlení.

Dotazy 1 až 11 proběhly v offline enginu, který používá pískoviště, a výsledky souhlasí. V Azure Data Exploreru jsme je nezkoušeli a dotaz 12 potřebuje skutečný workspace. Když ti vyjde něco jiného, porovnej to s CSV v `labs/data/`.

Časy jsou v UTC. Každý blok je samostatný dotaz. Online nad něj vlož blok `let` s tabulkou z `labs/data/data.kql`.

## Dotaz 1: Co servery posílají

```kql
SecurityEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Pocet = count() by Computer, EventID
| sort by Computer asc, EventID asc
```

Očekávaný výsledek: 8 řádků, dohromady 90 událostí.

| Computer | EventID | Pocet |
|---|---:|---:|
| ZK-SRV-DC01 | 4624 | 23 |
| ZK-SRV-DC01 | 4625 | 6 |
| ZK-SRV-DC01 | 4634 | 16 |
| ZK-SRV-DC01 | 4672 | 7 |
| ZK-SRV-FILE01 | 4624 | 14 |
| ZK-SRV-FILE01 | 4625 | 16 |
| ZK-SRV-FILE01 | 4634 | 7 |
| ZK-SRV-FILE01 | 4672 | 1 |

Vysvětlení: V datech jsou jen čtyři ID ze skupiny přihlášení. Události 4688, 4104 a správa účtů, které má DCR sbírat, tu nejsou, jejich XPath si proto na těchto datech neověříš.

## Dotaz 2: Past s „and“

```kql
SecurityEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Vsech = count(), ChybneAnd = countif(EventID == 4624 and EventID == 4625), SpravneOr = countif(EventID == 4624 or EventID == 4625)
```

Očekávaný výsledek: 1 řádek, Vsech 90, ChybneAnd 0, SpravneOr 59.

Vysvětlení: Podmínka se vyhodnocuje pro každou událost zvlášť a ta má jen jedno ID. Stejně se chová XPath v DCR. „Chci 4624 a 4625“ se zapisuje jako `or`.

## Dotaz 3: Minimal, nebo Common

```kql
SecurityEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Minimal = countif(EventID in (4624, 4625)), Common = countif(EventID in (4624, 4625, 4634, 4672)), ChybiVMinimal = countif(EventID in (4634, 4672))
```

Očekávaný výsledek: 1 řádek, Minimal 59, Common 90, ChybiVMinimal 31.

Vysvětlení: Seznamy obsahují jen ID, která se v datech vyskytují, celé sady jsou mnohem delší. Minimal by vynechal odhlášení (4634) a přidělení zvláštních oprávnění (4672). Pro auditora je to málo.

## Dotaz 4: Rozbor CEF řádku

```kql
let Radek = "<164>Nov  4 10:40:31 zk-fw01 CEF:0|Cvicny Vyrobce|ZK-Firewall|1.0|100|Traffic allowed|1|act=allow src=10.20.0.10 spt=32419 dst=203.0.113.145 dpt=443 proto=TCP app=ssl out=46310244 in=5120";
print SyslogMessage = Radek
| parse SyslogMessage with * "CEF:0|" DeviceVendor:string "|" DeviceProduct:string "|" DeviceVersion:string "|" DeviceEventClassID:string "|" Activity:string "|" LogSeverity:string "|act=" DeviceAction:string " src=" SourceIP:string " spt=" SourcePort:int " dst=" DestinationIP:string " dpt=" DestinationPort:int " proto=" Protocol:string " app=" ApplicationProtocol:string " out=" SentBytes:long " in=" ReceivedBytes:long
| project-away SyslogMessage
```

Očekávaný výsledek: 1 řádek, 15 sloupců. DeviceVendor `Cvicny Vyrobce`, DeviceProduct `ZK-Firewall`, DeviceVersion `1.0`, DeviceEventClassID `100`, Activity `Traffic allowed`, LogSeverity `1`, DeviceAction `allow`, SourceIP `10.20.0.10`, SourcePort 32419, DestinationIP `203.0.113.145`, DestinationPort 443, Protocol `TCP`, ApplicationProtocol `ssl`, SentBytes 46310244, ReceivedBytes 5120.

Vysvětlení: Hvězdička přeskočí hlavičku Syslogu. Ve skutečnosti tuhle práci udělá agent za tebe a v tabulce už jsou hotové sloupce. Vzor navíc spoléhá na pevné pořadí klíčů, je to cvičení, ne náhrada konektoru.

## Dotaz 5: Stejný záznam v tabulce

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where SourceIP == "10.20.0.10" and DestinationIP == "203.0.113.145"
| project TimeGenerated, DeviceVendor, DeviceProduct, DeviceAction, SourceIP, SourcePort, DestinationIP, DestinationPort, Protocol, ApplicationProtocol, SentBytes, ReceivedBytes, Activity, LogSeverity
```

Očekávaný výsledek: 1 řádek s časem 2026-11-04 10:40:31. Všechny společné sloupce mají stejné hodnoty jako v dotazu 4.

Vysvětlení: Chybí jen `DeviceVersion` a `DeviceEventClassID`. Skutečná tabulka je má, cvičná data ne.

## Dotaz 6: Kdo ještě mluvil se stejnou adresou

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DestinationIP == "203.0.113.145"
| summarize Spojeni = count(), Odeslano = sum(SentBytes), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by SourceIP
| sort by Odeslano desc
```

Očekávaný výsledek: 2 řádky.

| SourceIP | Spojeni | Odeslano | Prvni | Posledni |
|---|---:|---:|---|---|
| 10.20.0.10 | 1 | 46310244 | 2026-11-04 10:40:31 | 2026-11-04 10:40:31 |
| 10.20.1.17 | 6 | 7122 | 2026-11-03 08:42:19 | 2026-11-03 11:12:11 |

Vysvětlení: Notebook `10.20.1.17` posílal malá spojení přibližně po 30 minutách, souborový server jedno velké. Obojí firewall povolil a dal tomu závažnost 1. Bez sběru z firewallu by ti tahle stopa v `CommonSecurityLog` chyběla.

## Dotaz 7: Facility a úrovně

```kql
Syslog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Pocet = count() by Facility, SeverityLevel
| sort by Facility asc, SeverityLevel asc
```

Očekávaný výsledek: 5 řádků, dohromady 52 zpráv.

| Facility | SeverityLevel | Pocet |
|---|---|---:|
| auth | err | 12 |
| auth | info | 4 |
| cron | info | 13 |
| daemon | info | 13 |
| daemon | notice | 10 |

Vysvětlení: Kdybys nastavil `LOG_ERR` pro všechny facility, z `cron` a `daemon` by nepřišlo nic.

## Dotaz 8: Co zahodí LOG_ERR

```kql
Syslog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Facility == "auth"
| summarize Vsech = count(), Zustane = countif(SeverityLevel in ("err", "crit", "alert", "emerg")), Zmizi = countif(SeverityLevel !in ("err", "crit", "alert", "emerg"))
```

Očekávaný výsledek: 1 řádek, Vsech 16, Zustane 12, Zmizi 4.

Vysvětlení: V datech se z těchto úrovní vyskytuje jen `err`. Zmizely by čtyři zprávy `Accepted publickey for spravce`, tedy **úspěšná** přihlášení. Viděl bys, že někdo hádá heslo, ale ne že se někdo přihlásil. Proto pro `auth` nech úroveň `LOG_INFO` a šetři raději na `cron` nebo `daemon`.

## Dotaz 9: Není CEF i v tabulce Syslog?

```kql
Syslog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ProcessName contains "CEF" or SyslogMessage contains "CEF:0"
| count
```

Očekávaný výsledek: 1 řádek, Count 0.

Vysvětlení: Je to otočená podmínka z transformace proti duplicitám. Nenulové číslo by znamenalo, že stejné zprávy platíš dvakrát, nebo že CEF míří do špatné tabulky.

## Dotaz 10: Kdo logy posílá

```kql
SecurityEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Posilaji = dcount(Computer), JenZminene = dcountif(WorkstationName, isnotempty(WorkstationName))
```

Očekávaný výsledek: 1 řádek, Posilaji 2, JenZminene 15.

Vysvětlení: Události vznikly jen na dvou serverech. Notebooky v nich vidíš pouze jako protistranu přihlášení, jejich vlastní Security log nemáš. Chybí `ZK-NB-04`, který se objevuje jen jako účet počítače `ZK-NB-04$` bez názvu stanice. `dcount()` je obecně odhad, u tak malých čísel čekej přesnou hodnotu.

## Dotaz 11: Která tabulka zmlkla první

```kql
let Zacatek = datetime(2026-11-02);
let Konec = datetime(2026-11-06);
let Firewall = CommonSecurityLog
    | where TimeGenerated between (Zacatek .. Konec)
    | summarize Radku = count(), Posledni = max(TimeGenerated)
    | extend Tabulka = "CommonSecurityLog";
let Linux = Syslog
    | where TimeGenerated between (Zacatek .. Konec)
    | summarize Radku = count(), Posledni = max(TimeGenerated)
    | extend Tabulka = "Syslog";
let Windows = SecurityEvent
    | where TimeGenerated between (Zacatek .. Konec)
    | summarize Radku = count(), Posledni = max(TimeGenerated)
    | extend Tabulka = "SecurityEvent";
union Firewall, Linux, Windows
| project Tabulka, Radku, Posledni
| sort by Posledni asc
```

Očekávaný výsledek: 3 řádky.

| Tabulka | Radku | Posledni |
|---|---:|---|
| CommonSecurityLog | 67 | 2026-11-05 15:15:36 |
| SecurityEvent | 90 | 2026-11-05 23:47:09 |
| Syslog | 52 | 2026-11-05 23:55:15 |

Vysvětlení: Firewall mlčí od odpoledne 5. 11. Důkaz výpadku to není: večer a v noci má málo záznamů i v předchozích dnech. Je to důvod zkontrolovat forwarder a poslat testovací zprávu.

## Dotaz 12: Události z notebooků přes WEF

Tabulka `WindowsEvent` ve cvičných datech není. Dotaz je pro skutečný workspace s nasazeným WEF, období si uprav.

```kql online
WindowsEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where EventID == 4625
| summarize Pocet = count(), Posledni = max(TimeGenerated) by Computer, LogonType = tostring(EventData.LogonType)
| sort by Pocet desc
```

Očekávaný výsledek: v pískovišti chyba, že tabulka neexistuje; ve skutečném workspace jeden řádek pro každou dvojici stroj a typ přihlášení.

Vysvětlení: `EventData` je ve `WindowsEvent` typu dynamic, proto stačí tečka a `tostring()`. V `SecurityEvent` je to text. Vestavěné pravidlo nad `SecurityEvent` tyhle události neuvidí.
