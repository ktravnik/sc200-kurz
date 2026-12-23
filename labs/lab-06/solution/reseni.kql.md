# Lab 06: řešení dotazů

Pozor, tady je celé řešení. Všechny časy jsou v UTC. Rozhodnutí jsou v [rozhodnuti.md](rozhodnuti.md), pravidla a playbook v [navrh.md](navrh.md).

## Úkol 2: Kdo spouští kódovaný PowerShell

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where FileName =~ "powershell.exe" and ProcessCommandLine has "EncodedCommand"
| summarize Spusteni = count(), Zarizeni = dcount(DeviceName) by InitiatingProcessFileName, AccountName
| sort by Spusteni desc
```

Očekávaný výsledek: 2 řádky: `zk-sprava.exe` pod účtem `system` (4 spuštění na 4 zařízeních) a `winword.exe` pod účtem `lucie.horakova` (1 spuštění na 1 zařízení).

Název alertu je stejný, příběh ne. Nástroj správy zařízení spouští inventuru pod systémovým účtem. PowerShell spuštěný z Wordu je začátek útoku.

### Zkouška podmínek pro alert tuning

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where FileName =~ "powershell.exe" and ProcessCommandLine has "EncodedCommand"
| where not(InitiatingProcessFileName =~ "zk-sprava.exe" and AccountName =~ "system")
| project Timestamp, DeviceName, AccountName, InitiatingProcessFileName
```

Očekávaný výsledek: 1 řádek: 2026-11-03 08:41:07, `zk-nb-07.zelenakancelar.example`, `lucie.horakova`, `winword.exe`.

Přesně to chceš: čtyři neškodné alerty zmizí a skutečný zůstane. S podmínkou jen na účet `system` by tu Lucie zůstala také, ale pravidlo by schovalo jakýkoli kódovaný PowerShell pod systémovým účtem, tedy i útočníkův.

## Úkol 3: Indikátory z threat intelligence

### Původní dotaz pravidla

```kql
ThreatIntelIndicators
| where ObservableKey == "ipv4-addr:value"
| project ObservableValue, IsActive, ValidFrom, ValidUntil
| join kind=inner (
    CommonSecurityLog
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
  ) on $left.ObservableValue == $right.DestinationIP
| summarize Spojeni = count() by Den = startofday(TimeGenerated), DestinationIP, IsActive, ValidUntil
| sort by Den asc, DestinationIP asc
```

Očekávaný výsledek: 6 řádků. Adresa `192.0.2.143` má 3, 2, 2 a 3 spojení (2., 3., 4. a 5. 11.), adresa `203.0.113.145` má 6 spojení 3. 11. a 1 spojení 4. 11.

Adresa `192.0.2.143` má `IsActive` = false a platnost skončila 31. 10. 2026. V poli `Data` stojí, že už patří jinému webu. Všech 10 spojení je šum a kvůli nim pravidlo hlásí každý den.

### Opravený dotaz

```kql
ThreatIntelIndicators
| where ObservableKey == "ipv4-addr:value"
| where IsActive == true
| project ObservableValue, Confidence, ValidFrom, ValidUntil
| join kind=inner (
    CommonSecurityLog
    | where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
  ) on $left.ObservableValue == $right.DestinationIP
| where TimeGenerated >= ValidFrom and TimeGenerated <= ValidUntil
| summarize Spojeni = count(), OdeslanoBajtu = sum(SentBytes) by Den = startofday(TimeGenerated), SourceIP, DestinationIP, Confidence
| sort by Den asc
```

Očekávaný výsledek: 2 řádky pro `203.0.113.145` s `Confidence` 90: 3. 11. z `10.20.1.17` (6 spojení, 7 122 bajtů) a 4. 11. z `10.20.0.10` (1 spojení, 46 310 244 bajtů).

Ze čtyř denních alertů zbudou dva a oba patří k útoku. Druhý řádek je odliv asi 46 MB ze souborového serveru. Kdybys místo opravy pravidlo vypnul nebo jeho alerty zavíral, přišel bys právě o něj.

## Úkol 4: Kolikrát se ohlásí jeden útok

### Délka útoku

```kql
Syslog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ProcessName == "sshd" and SyslogMessage has "Failed password"
| parse SyslogMessage with * " from " Adresa " port " Port:int " " *
| summarize Pokusu = count(), Zacatek = min(TimeGenerated), Konec = max(TimeGenerated) by Computer, Adresa
```

Očekávaný výsledek: 1 řádek: `zk-lnx-web01`, `203.0.113.77`, 12 pokusů od 03:05:00 do 03:10:41 dne 2. 11.

### Které běhy pravidla útok vidí

```kql
let krok = 15m;
let lookback = 1h;
let prah = 10;
Syslog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ProcessName == "sshd" and SyslogMessage has "Failed password"
| parse SyslogMessage with * " from " Adresa " port " Port:int " " *
| extend Beh = range(bin(TimeGenerated, krok) + krok, bin(TimeGenerated, krok) + lookback, krok)
| mv-expand Beh to typeof(datetime)
| summarize Pokusu = count() by Beh, Adresa
| where Pokusu >= prah
| sort by Beh asc
```

Očekávaný výsledek: 4 řádky, běhy 03:15, 03:30, 03:45 a 04:00, v každém 12 pokusů z `203.0.113.77`.

Útok trval necelých šest minut, ale hodinový lookback ho vidí ve čtyřech bězích za sebou. Pravidlo má pravdu, jen se opakuje. S odmlkou na 1 hodinu zůstane první alert ve 03:15. V běhu 04:15 už útok v okně není.

Výpočet nepočítá s pětiminutovým zpožděním, které scheduled pravidla mají. To posouvá čas spuštění, počet alertů tady nezmění.

## Úkol 5: Neúspěšná přihlášení

### Co vidí práh 1

```kql
SecurityEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where EventID == 4625
| summarize Pokusu = count() by Hodina = bin(TimeGenerated, 1h), Computer, TargetUserName, IpAddress
| sort by Pokusu desc, Hodina asc
```

Očekávaný výsledek: 7 řádků; první je `svc-zaloha` na `ZK-SRV-FILE01` z `10.20.1.17` (4. 11. 09:00, 16 pokusů), zbylých 6 řádků na `ZK-SRV-DC01` má po jednom pokusu.

### Opravený dotaz

```kql
let prah = 10;
SecurityEvent
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where EventID == 4625
| summarize Pokusu = count(), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by Hodina = bin(TimeGenerated, 1h), Computer, TargetUserName, IpAddress
| where Pokusu >= prah
```

Očekávaný výsledek: 1 řádek: `svc-zaloha`, 16 pokusů od 09:48:00 do 09:57:30 dne 4. 11.

Mezi 1 a 16 je velká mezera, práh 5 by dopadl stejně. Práh 20 by útok přehlédl.

## Úkol 6: Jak úzká má být výjimka

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where UserPrincipalName == "michal.urban@zelenakancelar.example"
| summarize Pocet = count(), Posledni = max(TimeGenerated) by IPAddress, Location, ResultType, AuthenticationRequirement
| sort by IPAddress asc
```

Očekávaný výsledek: 4 řádky.

| IPAddress | Location | ResultType | Počet | Poslední |
|---|---|---|---|---|
| 192.0.2.10 | CZ | 0 | 3 | 2. 11. 15:42:09 |
| 192.0.2.88 | DE | 0 | 3 | 4. 11. 08:05:00 |
| 198.51.100.110 | CZ | 0 | 2 | 3. 11. 07:21:05 |
| 203.0.113.77 | NL | 50126 | 2 | 2. 11. 02:35:10 |

Berlínská přihlášení prošla s MFA. Poslední řádek je ale password spray, který zkoušel i Michala. Výjimka jen na účet by zavírala i incidenty z útočné adresy. Proto podmínka účet **AND** IP `192.0.2.88`.

Dvě věci si všimni a neschovávej je:

- Alert je z 5. 11. 11:05, ale v `SigninLogs` žádné přihlášení z Berlína ten den není, poslední je ze 4. 11.
- 3. 11. se Michal přihlásil v 07:21 z Prahy a v 07:55 z Berlína. Za 34 minut tam nedojedeš.

Obě přihlášení byla ze stejného spravovaného počítače `ZK-NB-10` a s MFA, takže to samo o sobě útok neznamená. Je to ale důvod, proč cestu potvrzuje člověk a proč má výjimka konec.

## Úkol 8: Co dostane playbook

```kql
AlertEvidence
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where EntityType == "User"
| project AlertId, Title, AccountUpn
| join kind=inner (
    AlertEvidence
    | where EntityType == "Ip"
    | project AlertId, RemoteIP
  ) on AlertId
| project Title, AccountUpn, RemoteIP
| sort by Title asc
```

Očekávaný výsledek: 4 řádky.

| Title | AccountUpn | RemoteIP |
|---|---|---|
| Mass download by a single user | lucie.horakova@zelenakancelar.example | 198.51.100.23 |
| Password Spray | tomas.kral@zelenakancelar.example | 203.0.113.77 |
| Suspicious inbox manipulation rule | tomas.kral@zelenakancelar.example | 198.51.100.23 |
| Unfamiliar sign-in properties | michal.urban@zelenakancelar.example | 192.0.2.88 |

První tři patří k útoku a mají vše, co playbook potřebuje. Čtvrtý řeší výjimka z úkolu 6. Alert `Email reported by user as not junk` má jen účet a `Connection to a custom network indicator` jen IP, proto tu chybí. Playbook s tím musí počítat.

## Navíc: co pravidla opravdu změnila

```kql online
SecurityIncident
| where ModifiedBy contains "Automation"
| project TimeGenerated, IncidentNumber, Title, Status, Classification, ClassificationComment, ModifiedBy
| sort by TimeGenerated desc
```

Očekávaný výsledek: závisí na tvém prostředí; v cvičných datech tabulka `SecurityIncident` není, dotaz tam proto skončí chybou.

Spusť ho jen ve skutečném Sentinelu. Pravidelně jím kontroluj, co výjimky zavírají.
