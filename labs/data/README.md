# Cvičná data: Zelená kancelář s.r.o.

Smyšlené logy z 2. až 5. listopadu 2026 (UTC). Firma, lidé, domény i adresy jsou
vymyšlené. Většina řádků je běžný provoz, mezi nimi je jeden souvislý příběh,
který máš najít. Řešení je v souboru `SOLUTION-pribeh.md`, otevři ho až nakonec.

Soubory vytvoří `python3 labs/data/generate.py`. Pevný seed zaručuje stejná data.

- `<Tabulka>.csv`: jedna tabulka na soubor
- `data.json`: všechny tabulky pro offline pískoviště
- `data.kql`: příkazy `let` s `datatable`, které vložíš před dotaz

Tabulky mají jen část skutečných sloupců. Názvy a typy odpovídají dokumentaci.
Data jsou z listopadu 2026. V ostrém portálu proto místo `ago()` piš pevná data;
offline pískoviště má čas zastavený na 2026-11-06 00:00 UTC.

| Tabulka | Řádků | Sloupců | Čas | Co obsahuje |
| --- | ---: | ---: | --- | --- |
| EmailEvents | 76 | 13 | Timestamp | Doručené, odeslané a zablokované e-maily (Defender XDR). |
| UrlClickEvents | 19 | 9 | Timestamp | Kliknutí na odkazy kontrolovaná službou Safe Links (Defender XDR). |
| SigninLogs | 156 | 14 | TimeGenerated | Interaktivní přihlášení uživatelů do Microsoft Entra ID (Sentinel). |
| DeviceProcessEvents | 85 | 13 | Timestamp | Spuštěné procesy na zařízeních (Defender XDR). |
| DeviceNetworkEvents | 74 | 13 | Timestamp | Síťová spojení ze zařízení (Defender XDR). |
| DeviceLogonEvents | 41 | 12 | Timestamp | Přihlášení k zařízením (Defender XDR). |
| DeviceFileEvents | 44 | 11 | Timestamp | Vytvoření a změny souborů na zařízeních (Defender XDR). |
| OfficeActivity | 66 | 11 | TimeGenerated | Auditní log Exchange Online a SharePointu (Sentinel). |
| CloudAppEvents | 29 | 14 | Timestamp | Aktivity v cloudových aplikacích (Defender XDR). |
| SecurityEvent | 90 | 12 | TimeGenerated | Log zabezpečení Windows ze serverů (Sentinel). |
| Syslog | 52 | 8 | TimeGenerated | Zprávy z linuxového webového serveru (Sentinel). |
| CommonSecurityLog | 67 | 14 | TimeGenerated | Záznamy firewallu ve formátu CEF (Sentinel). |
| MicrosoftGraphActivityLogs | 32 | 13 | TimeGenerated | Volání Microsoft Graph API (Sentinel). |
| ThreatIntelIndicators | 12 | 12 | TimeGenerated | Indikátory z threat intelligence (Sentinel). |
| AlertInfo | 8 | 8 | Timestamp | Hlavičky výstrah (Defender XDR). |
| AlertEvidence | 16 | 14 | Timestamp | Entity a důkazy k výstrahám, spojují se přes AlertId (Defender XDR). |
| **Celkem** | **867** | | | |
