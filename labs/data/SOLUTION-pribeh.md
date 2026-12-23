# Řešení: časová osa útoku

Pozor, tady je celé řešení. Časy jsou v UTC.

| Čas | Co se stalo | Kde to najdeš |
| --- | --- | --- |
| 2026-11-02 01:55:00 | Adresa 203.0.113.77 zkouší 8 portů na veřejné adrese firmy. | CommonSecurityLog |
| 2026-11-02 02:10:00 | Password spray: 22 účtů, u každého 2 pokusy ve dvou vlnách. | SigninLogs |
| 2026-11-02 02:36:53 | Uhodnuté heslo: účet tomas.kral@zelenakancelar.example se přihlásil z 203.0.113.77 bez MFA. | SigninLogs |
| 2026-11-02 03:05:00 | 12 neúspěšných pokusů o SSH na zk-lnx-web01 ze stejné adresy 203.0.113.77. | Syslog |
| 2026-11-02 19:32:18 | Přihlášení tomas.kral@zelenakancelar.example ze Singapuru (198.51.100.23), uživatel jinak pracuje z Prahy. | SigninLogs |
| 2026-11-02 19:41:05 | Ve schránce vzniká pravidlo s názvem „.“, které schovává poštu do složky RSS Feeds. | OfficeActivity, CloudAppEvents |
| 2026-11-03 08:14:20 | Phishing z podobné domény zelena-kancelar.example šesti lidem, čtyřem do doručené pošty. | EmailEvents |
| 2026-11-03 08:37:44 | Na odkaz klikla jediná osoba: lucie.horakova@zelenakancelar.example. | UrlClickEvents |
| 2026-11-03 08:39:02 | Na zk-nb-07 se stáhl dokument faktura-2026-1187.docm. | DeviceFileEvents |
| 2026-11-03 08:41:07 | winword.exe spouští powershell.exe s kódovaným příkazem. | DeviceProcessEvents |
| 2026-11-03 08:42:00 | Pravidelná spojení po 30 minutách na 203.0.113.145; adresa je v ThreatIntelIndicators. | DeviceNetworkEvents, CommonSecurityLog |
| 2026-11-03 09:05:10 | Průzkum prostředí: whoami, net group, nltest. | DeviceProcessEvents |
| 2026-11-04 09:48:00 | 16 neúspěšných přihlášení (4625) účtu svc-zaloha na ZK-SRV-FILE01 z 10.20.1.17. | SecurityEvent, DeviceLogonEvents |
| 2026-11-04 10:12:09 | Úspěšné RDP (4624, typ 10) ze zk-nb-07 na souborový server pod účtem svc-zaloha. | SecurityEvent, DeviceLogonEvents, DeviceNetworkEvents |
| 2026-11-04 10:20:15 | Na serveru se kopírují firemní soubory a balí do archivu zal.7z. | DeviceFileEvents, DeviceProcessEvents |
| 2026-11-04 10:40:30 | Ze serveru odchází asi 46 MB na 203.0.113.145. | CommonSecurityLog, DeviceNetworkEvents |
| 2026-11-04 11:02:33 | Přihlášení lucie.horakova@zelenakancelar.example ze stejné singapurské adresy 198.51.100.23. | SigninLogs |
| 2026-11-04 11:20:00 | Hromadné stažení 24 souborů ze SharePointu za necelých 13 minut. | OfficeActivity, CloudAppEvents |
| 2026-11-04 12:05:00 | Skript přes Graph API vypisuje uživatele, skupiny a role (10 volání). | MicrosoftGraphActivityLogs |
| 2026-11-05 07:50:12 | Po resetu hesla se útočník zkouší přihlásit znovu, neúspěšně. | SigninLogs |

## Klíčové stopy

- Password spray, sken portů a SSH: `203.0.113.77`
- Přihlášení ze Singapuru, stahování a Graph API: `198.51.100.23`
- Odesílatel phishingu: `198.51.100.66`, doména `zelena-kancelar.example`
- Řídicí server z indikátorů: `203.0.113.145`
- Zneužité účty: `tomas.kral@zelenakancelar.example`, `lucie.horakova@zelenakancelar.example`, `svc-zaloha`
- Zasažená zařízení: `zk-nb-07`, `zk-srv-file01`

## Falešné stopy

- michal.urban v Berlíně: služební cesta, přihlášení s MFA.
- hana.ruzickova a New-InboxRule: běžné pravidlo na newslettery z firemní adresy.
- Kódovaný PowerShell pod zk-sprava.exe: nástroj správy zařízení.
- ondrej.benes a RDP na souborový server: správce serveru.
- 192.0.2.143 v indikátorech: neaktivní, prošlý záznam.

K útoku patří 193 z 867 řádků (22 %).

| Tabulka | Řádků útoku |
| --- | ---: |
| EmailEvents | 6 |
| UrlClickEvents | 1 |
| SigninLogs | 48 |
| DeviceProcessEvents | 7 |
| DeviceNetworkEvents | 12 |
| DeviceLogonEvents | 5 |
| DeviceFileEvents | 8 |
| OfficeActivity | 25 |
| CloudAppEvents | 7 |
| SecurityEvent | 18 |
| Syslog | 12 |
| CommonSecurityLog | 15 |
| MicrosoftGraphActivityLogs | 10 |
| ThreatIntelIndicators | 2 |
| AlertInfo | 5 |
| AlertEvidence | 12 |
