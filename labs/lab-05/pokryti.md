# Tabulka pokrytí

Jak vyplňovat:

- **Taktika a technika:** jen z tabulky v úkolu 8 v [README.md](README.md). Když tam nic nesedí, napiš „není v podkladech“.
- **Alert Microsoftu:** název z výsledku úkolu 7, nebo „žádný“.
- **Moje pravidlo:** A, B, C, nebo pomlčka.
- **Stav:** `pokryto` (alert už byl), `nově` (najde to až tvoje pravidlo), `díra` (nenajde to nic).

Časy jsou v UTC.

| # | Čas | Krok útoku | Tabulka s důkazem | Taktika | Technika | Alert Microsoftu | Moje pravidlo | Stav |
|---:|---|---|---|---|---|---|---|---|
| 1 | 2. 11. 02:10 | Z jedné adresy se zkouší hesla k 22 účtům | `SigninLogs` | | | | | |
| 2 | 2. 11. 03:05 | 12 neúspěšných pokusů o SSH na webový server | `Syslog` | | | | | |
| 3 | 2. 11. 19:32 | Přihlášení uhodnutým heslem ze Singapuru | `SigninLogs` | | | | | |
| 4 | 2. 11. 19:41 | Pravidlo ve schránce schovává poštu | `OfficeActivity`, `CloudAppEvents` | | | | | |
| 5 | 3. 11. 08:14 | Phishing z podobné domény | `EmailEvents` | | | | | |
| 6 | 3. 11. 08:41 | Word spustil PowerShell | `DeviceProcessEvents` | | | | | |
| 7 | 3. 11. 08:42 | Pravidelná spojení na řídicí server | `DeviceNetworkEvents` | | | | | |
| 8 | 3. 11. 09:05 | Průzkum: whoami, net group, nltest | `DeviceProcessEvents` | | | | | |
| 9 | 4. 11. 09:48 | Hádání hesla k účtu svc-zaloha | `DeviceLogonEvents`, `SecurityEvent` | | | | | |
| 10 | 4. 11. 10:12 | Úspěšné RDP na souborový server | `DeviceLogonEvents`, `SecurityEvent` | | | | | |
| 11 | 4. 11. 10:40 | Ze serveru odchází archiv na řídicí server | `DeviceNetworkEvents`, `CommonSecurityLog` | | | | | |
| 12 | 4. 11. 11:20 | Hromadné stažení souborů ze SharePointu | `OfficeActivity`, `CloudAppEvents` | | | | | |
| 13 | 4. 11. 12:05 | Výpis uživatelů a skupin přes Graph API | `MicrosoftGraphActivityLogs` | | | | | |

## Souhrn

| Otázka | Odpověď |
|---|---|
| Kolik kroků z 13 pokryly alerty Microsoftu? | |
| Kolik jich přidala moje pravidla? | |
| Které moje pravidlo hlídá totéž co existující alert? Má i tak smysl? | |
| Kterou díru bych zavřel jako první a čím? | |
