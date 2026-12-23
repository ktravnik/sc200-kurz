# Lab 03: hotová časová osa

Časy jsou v UTC. Řádky 1–15 vrátí dotaz z úkolu 7, řádek B pochází z bonusu B.

| # | Čas | Tabulka | Kde | Co se stalo | Fáze |
|---|---|---|---|---|---|
| 1 | 3. 11. 08:14:20 | EmailEvents | pošta | Phishing z `zelena-kancelar.example` šesti lidem, čtyřem do doručené pošty | Doručení |
| 2 | 3. 11. 08:37:44 | UrlClickEvents | lucie.horakova | Povolené kliknutí na odkaz `faktura-2026-1187` | Kliknutí |
| B | 3. 11. 08:39:02 | DeviceFileEvents | zk-nb-07 | Prohlížeč uložil `faktura-2026-1187.docm` | Stažení |
| 3 | 3. 11. 08:40:51 | DeviceProcessEvents | zk-nb-07 | Word otevřel stažený dokument | Spuštění |
| 4 | 3. 11. 08:41:07 | DeviceProcessEvents | zk-nb-07 | Word spustil PowerShell s kódovaným příkazem | Spuštění |
| 5 | 3. 11. 08:42:18 | DeviceNetworkEvents | zk-nb-07 | První z 10 spojení na 203.0.113.145:443, asi po 30 minutách | Řídicí server |
| 6 | 3. 11. 09:05:10 | DeviceProcessEvents | zk-nb-07 | `whoami /groups` | Průzkum |
| 7 | 3. 11. 09:05:42 | DeviceProcessEvents | zk-nb-07 | `net group "Domain Admins" /domain` | Průzkum |
| 8 | 3. 11. 09:06:30 | DeviceProcessEvents | zk-nb-07 | `nltest /dclist:zelenakancelar` | Průzkum |
| 9 | 4. 11. 10:11:49 | DeviceProcessEvents | zk-nb-07 | PowerShell spustil `mstsc.exe /v:zk-srv-file01` | Přesun na server |
| 10 | 4. 11. 10:11:54 | DeviceNetworkEvents | zk-nb-07 | RDP na 10.20.0.10:3389 | Přesun na server |
| 11 | 4. 11. 10:31:40 | DeviceProcessEvents | zk-srv-file01 | Účet svc-zaloha balí archiv `zal.7z` | Sběr dat |
| 12 | 4. 11. 10:40:30 | DeviceNetworkEvents | zk-srv-file01 | `curl.exe` se připojil na 203.0.113.145:443 | Pravděpodobné vynesení |
| 13 | 4. 11. 11:02:33 | SigninLogs | lucie.horakova | Úspěšné přihlášení ze Singapuru (198.51.100.23) bez MFA | Zneužití účtu |
| 14 | 5. 11. 07:50:12 | SigninLogs | lucie.horakova | Neúspěch 50126 ze stejné adresy | Pokus o návrat |
| 15 | 5. 11. 07:51:40 | SigninLogs | lucie.horakova | Neúspěch 50126 ze stejné adresy | Pokus o návrat |

## Souhrn v pěti větách

Dne 3. 11. v 08:14 dorazil šesti lidem phishing z domény podobné firemní. Kliknutí je doložené u jediného účtu, lucie.horakova, za 23 minut a 24 sekund. Za další tři a půl minuty spustil Word na zk-nb-07 PowerShell a ten se začal hlásit na 203.0.113.145. Druhý den se útočník přes vzdálenou plochu dostal na zk-srv-file01, kde pod účtem svc-zaloha zabalil data a připojil se na stejnou adresu. Účet lucie.horakova byl potom použit ze Singapuru.

## Co z dat neplyne

- **Jak útočník získal heslo.** Vidíš jen, že se 4. 11. přihlásil. Krádež hesla z notebooku je pravděpodobná, ale žádný řádek ji nedokazuje.
- **Co přesně odešlo ze serveru.** Archiv a spojení po něm jsou doložené, objem ani obsah přenosu v pěti tabulkách není.
- **Co dělal kódovaný příkaz.** V datech je místo něj zástupný text.
- **Proč 5. 11. přihlášení selhalo.** Heslo už neplatilo, ale kdo a kdy ho změnil, tyto tabulky neříkají.
