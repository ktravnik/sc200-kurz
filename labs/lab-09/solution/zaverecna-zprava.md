# Závěrečná zpráva o incidentu

*Vzorové řešení. Vyšetření je uzavřené, náprava ne. Zpráva proto poctivě říká, co ještě hotové není.*

| | |
|---|---|
| Incidenty | 4101 a 4103 (navrženo sloučení) |
| Zpráva ke dni | 5. 11. 2026, 14:00 UTC |
| Autor | SOC ranní směna |
| Závažnost | High |
| Klasifikace | True positive / True Positive |
| Stav | In progress: napadený notebook není izolovaný a Tomášův účet není zabezpečený |

## 1. Shrnutí pro vedení

> Útočník 2. listopadu uhodl heslo jednoho zaměstnance a 3. listopadu ovládl notebook Lucie Horákové přes podvodnou fakturu. Z notebooku se 4. listopadu dostal na souborový server a do cloudového úložiště. Ven odešlo asi 46 MB dat, pravděpodobně včetně mezd a personálního přehledu, a k tomu 24 souborů se zakázkami. Zatím je hotový jen reset hesla paní Horákové, zbytek zadržení probíhá dnes odpoledne. Potřebujeme od vás rozhodnutí o odpojení souborového serveru a o tom, koho o úniku informovat.

## 2. Časová osa

| Čas (UTC) | Co se stalo | Důkaz | Alert? |
|---|---|---|---|
| 2. 11. 02:10–02:53 | Password spray z `203.0.113.77`: 44 pokusů na 22 účtů | SigninLogs | 02:58, Password Spray |
| 2. 11. 02:36:53 | Uspěl účet `tomas.kral`, bez MFA | SigninLogs | ne samostatně |
| 2. 11. 19:32:18 | Přihlášení `tomas.kral` ze Singapuru, `198.51.100.23` | SigninLogs | ne |
| 2. 11. 19:41:05 | Pravidlo „.“ schovává zprávy se slovy faktura, heslo, IT podpora | OfficeActivity | 19:45, inbox manipulation rule |
| 3. 11. 08:14 | Podvodná faktura šesti lidem, čtyřem do doručené pošty | EmailEvents | ne |
| 3. 11. 08:37:44 | Lucie klikla na odkaz | UrlClickEvents | ne |
| 3. 11. 08:41:07 | Word na `zk-nb-07` spustil kódovaný PowerShell | DeviceProcessEvents | 08:52, PowerShell |
| 3. 11. 08:42:18 | První spojení na řídicí server `203.0.113.145` | DeviceNetworkEvents | 09:10, custom network indicator |
| 4. 11. 09:48–09:57 | 16 neúspěšných přihlášení `svc-zaloha` na `zk-srv-file01` | SecurityEvent | ne |
| 4. 11. 10:12:09 | Úspěšná vzdálená plocha na server pod `svc-zaloha` | SecurityEvent | ne |
| 4. 11. 10:32:05 | Archiv `zal.7z` s firemními dokumenty | DeviceFileEvents | ne |
| 4. 11. 10:40:31 | Server odeslal 46,3 MB na `203.0.113.145` | CommonSecurityLog | ne |
| 4. 11. 11:02:33 | Přihlášení `lucie.horakova` ze Singapuru, bez MFA | SigninLogs | ne |
| 4. 11. 11:20–11:32 | Stažení 24 souborů ze SharePointu | OfficeActivity | 11:40, Mass download |
| 4. 11. 12:05–12:06 | 10 volání Graph API: uživatelé, skupiny, role | MicrosoftGraphActivityLogs | ne |
| 5. 11. 07:50–07:51 | Dva neúspěšné pokusy o Luciin účet | SigninLogs | ne |

## 3. Rozsah

| Typ | Entita | Stav | Důkaz |
|---|---|---|---|
| Účet | `tomas.kral` | zasažený | přihlášení útočníka 2. 11. |
| Účet | `lucie.horakova` | zasažený | přihlášení útočníka 4. 11. |
| Účet | `svc-zaloha` | zasažený | vzdálená plocha z cizího notebooku |
| Účty | `jana.mala`, `petr.svoboda`, `alena.kucerova` | ohrožené | faktura ve schránce, kliknutí v datech není |
| Účty | `filip.marek`, `hana.ruzickova` | ohrožené | faktura v nevyžádané poště |
| Zařízení | `zk-nb-07` | zasažené | PowerShell a řídicí server |
| Zařízení | `zk-srv-file01` | zasažené, **bez alertu** | archiv a odeslaná data |
| Data | 6 dokumentů a `zal.7z` na serveru | pravděpodobně unikla | velikost a čas přenosu |
| Data | 24 souborů z webu `zakazky` | stažená útočníkem | OfficeActivity |

## 4. Příčina

Dva vstupy: uhodnuté heslo a otevřený dokument z podvodného e-mailu. Pomohlo, že k přihlášení ze zahraničí stačilo heslo, že se servisní účet směl přihlásit vzdálenou plochou a že po prvním alertu nikdo neověřil úspěšná přihlášení.

## 5. Co jsme udělali

| Čas (UTC) | Krok | Kdo | Ověřeno čím |
|---|---|---|---|
| 4. 11. 15:40 | Reset hesla `lucie.horakova` | Helpdesk | dva neúspěšné pokusy útočníka 5. 11. |
| 5. 11. 14:00 | Určení rozsahu a návrh sloučení | SOC ranní směna | dotazy v [reseni.kql.md](reseni.kql.md) |

## 6. Co zbývá

| Krok | Vlastník | Termín |
|---|---|---|
| Izolovat `zk-nb-07` | SOC | 5. 11. 14:15 |
| Zakázat `svc-zaloha` | Ondřej Beneš | 5. 11. 14:15 |
| Zabezpečit účty Tomáše a Lucie včetně relací | správce identit | 5. 11. 14:30 |
| Rozhodnout o izolaci serveru | SOC s Ondřejem Benešem | 5. 11. 14:30 |
| Ostatní úkoly a obnova | viz [pripad.md](pripad.md) | do 6. 11. 12:00 |

## 7. Co nevíme

- Jestli přenesených 46,3 MB byl opravdu `zal.7z`. Sedí velikost i čas, obsah přenosu ale nevidíme.
- Jak útočník získal Luciino heslo. Notebook měl pod kontrolou, konkrétní krádež hesla v datech není.
- Jak uhodl heslo `svc-zaloha`. Vidíme 16 selhání a jeden úspěch.
- Co přesně kódovaný PowerShell dělal. V datech je jen zástupný text.
- Jestli Tomášovo heslo někdo změnil. Zápis o tom chybí.
- Jestli `203.0.113.77` a `198.51.100.23` patří jednomu útočníkovi. Spojuje je účet `tomas.kral`, přímý důkaz nemáme.

## 8. Poučení

- U každého password spray hned ověřit, zda některý pokus uspěl.
- Vyžadovat MFA a omezit servisní účty.
- Přidat detekci pro boční pohyb na server: nejzávažnější část útoku proběhla bez jediného alertu.
- Reset hesla spojit s odvoláním relací a rozhodnutím o zařízení v jednom postupu.
