# Lab 10: řešení v KQL

Otevři až po vlastním pokusu. Každý blok je samostatný dotaz a jde celý zkopírovat do pískoviště. Všechny časy jsou v UTC.

## Úkol 1: Která zařízení mají alert

```kql
AlertEvidence
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where isnotempty(DeviceName)
| summarize Dukazu = count() by DeviceName, Title, Severity
| sort by DeviceName asc, Title asc
```

Očekávaný výsledek: 3 řádky. `zk-nb-07` má dva alerty s vážností High (*Connection to a custom network indicator*, 2 důkazy, a *Suspicious PowerShell command line*, 2 důkazy), `zk-nb-12` jeden Informational (*Unwanted software was prevented*, 1 důkaz).

Souborový server tu chybí. Žádný alert na něj neukazuje, přesto je napadený. Najdeš ho až lovem v úkolech 5 a 6.

## Úkol 2: Vstupní soubor

```kql
DeviceFileEvents
| where Timestamp between (datetime(2026-11-03) .. datetime(2026-11-04))
| where DeviceName startswith "zk-nb-07"
| project Timestamp, ActionType, FileName, FolderPath, FileSize, SHA1, InitiatingProcessFileName, FileOriginUrl
| sort by Timestamp asc
```

Očekávaný výsledek: 1 řádek z 08:39:02. Edge (`msedge.exe`) vytvořil `C:\Users\lucie.horakova\Downloads\faktura-2026-1187.docm`, 48 213 bajtů, SHA1 `0661fd5e4c42abbc34414e200d78f7fb0d041814`, z adresy `https://dokumenty.zelena-kancelar.example/faktura-2026-1187`.

Cestu použiješ v live response. Podle SHA1 poznáš, že stažený vzorek je opravdu ten soubor.

Máš ho jen Lucie? Hledej podle hashe i jména v celé firmě:

```kql
DeviceFileEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where SHA1 == "0661fd5e4c42abbc34414e200d78f7fb0d041814" or FileName =~ "faktura-2026-1187.docm"
| summarize Zaznamu = count(), Zarizeni = dcount(DeviceName), Kde = make_set(DeviceName)
```

Očekávaný výsledek: 1 řádek, 1 záznam na 1 zařízení (`zk-nb-07.zelenakancelar.example`).

Izolovat kvůli tomuto souboru další notebooky tedy není důvod.

## Úkol 3: Co se na notebooku spustilo

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DeviceName startswith "zk-nb-07"
| where FileName =~ "winword.exe" or InitiatingProcessFileName in~ ("winword.exe", "powershell.exe")
| project Timestamp, InitiatingProcessFileName, FileName, ProcessId, ProcessCommandLine
| sort by Timestamp asc
```

Očekávaný výsledek: 7 řádků, z toho 6 patří k útoku.

| Čas | Rodič | Proces | PID | K útoku? |
|---|---|---|---:|---|
| 3. 11. 08:40:51 | explorer.exe | winword.exe (otevírá fakturu) | 3279 | ano |
| 3. 11. 08:41:07 | winword.exe | powershell.exe s `-EncodedCommand` | 18662 | ano |
| 3. 11. 08:44:34 | winword.exe | splwow64.exe | 1719 | **ne**, jiný dokument (`nabidka.docx`) |
| 3. 11. 09:05:10 | powershell.exe | whoami.exe | 25462 | ano |
| 3. 11. 09:05:42 | powershell.exe | net.exe | 16259 | ano |
| 3. 11. 09:06:30 | powershell.exe | nltest.exe | 11993 | ano |
| 4. 11. 10:11:49 | powershell.exe | mstsc.exe na `zk-srv-file01` | 23554 | ano |

PID platilo v okamžiku záznamu. V live response si proces znovu najdi podle jména.

## Úkol 4: Je kódovaný PowerShell vždy útok?

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where FileName =~ "powershell.exe" and ProcessCommandLine has "EncodedCommand"
| summarize Spusteni = count(), Zarizeni = make_set(DeviceName) by InitiatingProcessFileName, AccountName
| sort by Spusteni desc
```

Očekávaný výsledek: 2 řádky. `zk-sprava.exe` pod účtem `system` má 4 spuštění na 4 zařízeních (`zk-nb-05`, `zk-nb-11`, `zk-nb-16`, `zk-nb-14`), `winword.exe` pod účtem `lucie.horakova` 1 spuštění na `zk-nb-07`.

Rozhoduje rodič a účet, ne samotný přepínač. Nástroj správy zařízení neizoluješ (karta C).

## Úkol 5: Cena čekání

Druhý alert přišel 3. 11. v 09:10. Představ si, že bys v 09:15 izoloval. Co se stalo potom?

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-03 09:15:00) .. datetime(2026-11-06))
| where DeviceName startswith "zk-nb-07"
| where RemoteIP == "203.0.113.145" or RemotePort == 3389
| summarize Spojeni = count(), Prvni = min(Timestamp), Posledni = max(Timestamp) by RemoteIP, RemotePort, InitiatingProcessFileName
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky. Na `203.0.113.145:443` odešlo z `powershell.exe` ještě 8 spojení (3. 11. od 09:42:04 do 13:12:05). Na `10.20.0.10:3389` vedlo 1 spojení z `mstsc.exe` (4. 11. v 10:11:54), tedy vzdálená plocha na souborový server.

Izolace odpojí zařízení od sítě, proto by tato spojení neměla projít. Je to úsudek, z dat ho dokázat nejde.

Kdo všechno mluvil s řídicím serverem:

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RemoteIP == "203.0.113.145"
| summarize Spojeni = count(), Prvni = min(Timestamp), Posledni = max(Timestamp) by DeviceName, InitiatingProcessFileName, InitiatingProcessAccountName
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky. `zk-nb-07` přes `powershell.exe` 10 spojení (3. 11. od 08:42:18 do 13:12:05), `zk-srv-file01` přes `curl.exe` pod účtem `svc-zaloha` 1 spojení (4. 11. v 10:40:30).

Druhý řádek je napadený server bez jediného alertu.

## Úkol 6: Co se dělo na serveru

```kql
DeviceFileEvents
| where Timestamp between (datetime(2026-11-04) .. datetime(2026-11-05))
| where DeviceName startswith "zk-srv-file01"
| project Timestamp, FileName, FolderPath, FileSize, InitiatingProcessFileName, InitiatingProcessAccountName
| sort by Timestamp asc
```

Očekávaný výsledek: 7 řádků, všechny pod účtem `svc-zaloha` ve složce `C:\ProgramData\zal\`. Od 10:20:15 do 10:25:15 šest dokumentů přes `explorer.exe`, v 10:32:05 archiv `zal.7z` (46 120 500 bajtů) přes `7z.exe`.

Sečti velikosti:

```kql
DeviceFileEvents
| where Timestamp between (datetime(2026-11-04) .. datetime(2026-11-05))
| where DeviceName startswith "zk-srv-file01"
| extend Druh = iff(FileName endswith ".7z", "archiv", "dokumenty")
| summarize Souboru = count(), Bajtu = sum(FileSize) by Druh
| sort by Druh asc
```

Očekávaný výsledek: 2 řádky. `archiv`: 1 soubor, 46 120 500 bajtů. `dokumenty`: 6 souborů, 10 652 270 bajtů.

Archiv je víc než čtyřikrát větší než dokumenty, které vidíš. Mohlo v něm být víc souborů, data to ale nedokazují. Proto potřebuješ jeho obsah prověřit.

Kdo archiv vytvořil:

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-04) .. datetime(2026-11-05))
| where DeviceName startswith "zk-srv-file01"
| project Timestamp, AccountName, InitiatingProcessParentFileName, InitiatingProcessFileName, FileName, FolderPath, ProcessId, ProcessCommandLine
```

Očekávaný výsledek: 1 řádek z 10:31:40. `explorer.exe` → `cmd.exe` → `7z.exe` (PID 4016), příkaz `7z.exe a zal.7z`, účet `svc-zaloha`.

Program leží v `C:\Program Files\7-Zip\`. Není to malware, útočník zneužil nainstalovaný nástroj. `7z.exe` proto nemaž.

## Úkol 7: Společná osa obou zařízení

```kql
let Zacatek = datetime(2026-11-03 08:39:00);
let Konec = datetime(2026-11-04 10:45:00);
let Procesy = DeviceProcessEvents
    | where Timestamp between (Zacatek .. Konec)
    | where (DeviceName startswith "zk-nb-07" and (InitiatingProcessFileName =~ "powershell.exe" or ProcessCommandLine contains "faktura-2026-1187" or InitiatingProcessCommandLine contains "faktura-2026-1187")) or DeviceName startswith "zk-srv-file01"
    | project Timestamp, DeviceName, Zdroj = "proces", Detail = strcat(InitiatingProcessFileName, " > ", FileName);
let Soubory = DeviceFileEvents
    | where Timestamp between (Zacatek .. Konec)
    | where FileName =~ "faktura-2026-1187.docm" or FolderPath startswith @"C:\ProgramData\zal"
    | project Timestamp, DeviceName, Zdroj = "soubor", Detail = FolderPath;
let Sit = DeviceNetworkEvents
    | where Timestamp between (Zacatek .. Konec)
    | where RemoteIP == "203.0.113.145" or (DeviceName startswith "zk-nb-07" and RemotePort == 3389)
    | project Timestamp, DeviceName, Zdroj = "síť", Detail = strcat(InitiatingProcessFileName, " > ", RemoteIP);
union Procesy, Soubory, Sit
| sort by Timestamp asc
```

Očekávaný výsledek: 27 řádků (7 procesů, 8 souborů, 12 spojení). Začíná 3. 11. v 08:39:02 stažením faktury a končí 4. 11. v 10:40:30 spojením ze serveru na `203.0.113.145`.

Mezi vznikem archivu (10:32:05) a spojením ven (10:40:30) uběhlo 8 minut a 25 sekund. Tak krátké bylo okno pro kartu B.

## Bonus: Kolik dat odešlo

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DestinationIP == "203.0.113.145"
| summarize Spojeni = count(), OdeslanoBajtu = sum(SentBytes) by SourceIP
| sort by OdeslanoBajtu desc
```

Očekávaný výsledek: 2 řádky. `10.20.0.10` (server) 1 spojení a 46 310 244 bajtů, `10.20.1.17` (notebook) 6 spojení a 7 122 bajtů.

Objem odpovídá archivu `zal.7z`. Firewall zná velikost, ne obsah, takže jde o silnou stopu, ne o úplný důkaz. Z notebooku má navíc jen 6 z 10 spojení: jeden zdroj nestačí.
