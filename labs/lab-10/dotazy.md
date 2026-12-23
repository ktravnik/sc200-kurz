# Lab 10: rozpracované dotazy

Startovní soubor k úkolům z [README.md](README.md). Místo `____` doplň hodnotu, sloupec nebo tabulku. Dokud v dotazu nějaké `____` zbývá, skončí chybou. Pod dotaz si zapiš nález: přijde ti vhod u karet i v plánu live response.

## Úkol 1: Která zařízení mají alert

```text
AlertEvidence
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where isnotempty(____)
| summarize Dukazu = count() by DeviceName, ____, Severity
| sort by DeviceName asc, Title asc
```

Zařízení a alerty:

## Úkol 2: Vstupní soubor

```text
____
| where Timestamp between (datetime(2026-11-03) .. datetime(2026-11-04))
| where DeviceName startswith "zk-nb-07"
| project Timestamp, ActionType, FileName, ____, FileSize, ____, InitiatingProcessFileName, FileOriginUrl
| sort by Timestamp asc
```

Celá cesta / SHA1:

Druhý dotaz, zda soubor je i jinde ve firmě, napiš celý:

```text

```

## Úkol 3: Co se na notebooku spustilo

```text
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where DeviceName startswith "zk-nb-07"
| where FileName =~ "winword.exe" or InitiatingProcessFileName in~ ("____", "____")
| project Timestamp, InitiatingProcessFileName, FileName, ____, ProcessCommandLine
| sort by Timestamp asc
```

Řádek, který k útoku nepatří, a proč:

## Úkol 4: Je kódovaný PowerShell vždy útok?

```text
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where FileName =~ "powershell.exe" and ProcessCommandLine has "____"
| summarize Spusteni = count(), Zarizeni = make_set(DeviceName) by ____, AccountName
| sort by Spusteni desc
```

Podle čeho poznám správu od útoku:

## Úkol 5: Cena čekání

```text
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-03 09:15:00) .. datetime(2026-11-06))
| where DeviceName startswith "zk-nb-07"
| where RemoteIP == "____" or RemotePort == ____
| summarize Spojeni = count(), Prvni = min(Timestamp), Posledni = max(Timestamp) by RemoteIP, RemotePort, InitiatingProcessFileName
| sort by Prvni asc
```

Co by izolace v 09:15 zřejmě zastavila:

Druhý dotaz, která zařízení v celé firmě mluvila s řídicím serverem, napiš celý:

```text

```

## Úkol 6: Co se dělo na serveru

```text
DeviceFileEvents
| where Timestamp between (datetime(2026-11-04) .. datetime(2026-11-05))
| where DeviceName startswith "____"
| project Timestamp, FileName, FolderPath, FileSize, InitiatingProcessFileName, ____
| sort by Timestamp asc
```

```text
DeviceFileEvents
| where Timestamp between (datetime(2026-11-04) .. datetime(2026-11-05))
| where DeviceName startswith "____"
| extend Druh = iff(FileName endswith "____", "archiv", "dokumenty")
| summarize Souboru = count(), Bajtu = sum(____) by Druh
| sort by Druh asc
```

Velikost archivu a dokumentů, co je na tom divné:

Třetí dotaz, který proces archiv vytvořil, napiš celý:

```text

```

## Úkol 7: Společná osa obou zařízení

```text
let Zacatek = datetime(2026-11-03 08:39:00);
let Konec = datetime(2026-11-04 10:45:00);
let Procesy = DeviceProcessEvents
    | where Timestamp between (Zacatek .. Konec)
    | where ____
    | project Timestamp, DeviceName, Zdroj = "proces", Detail = strcat(InitiatingProcessFileName, " > ", FileName);
let Soubory = DeviceFileEvents
    | where Timestamp between (Zacatek .. Konec)
    | where ____
    | project Timestamp, DeviceName, Zdroj = "soubor", Detail = FolderPath;
let Sit = DeviceNetworkEvents
    | where Timestamp between (Zacatek .. Konec)
    | where ____
    | project Timestamp, DeviceName, Zdroj = "síť", Detail = strcat(InitiatingProcessFileName, " > ", RemoteIP);
____ Procesy, Soubory, Sit
| sort by Timestamp asc
```

Čas mezi vznikem archivu a spojením ven:
