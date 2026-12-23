# Lab 03: hotový seznam entit

*Zasažená* entita je ta, které útok ublížil nebo ji útočník ovládal. *Související* pomáhá případ vysvětlit. *Ohrožená* zprávu dostala, ale kliknutí ani jiná stopa u ní není.

## Účty

| Účet | Stav | Důkaz |
|---|---|---|
| lucie.horakova@zelenakancelar.example | **Zasažený** | Kliknutí 3. 11. 08:37:44, procesy na zk-nb-07, přihlášení ze Singapuru 4. 11. 11:02:33 |
| svc-zaloha | **Zasažený** | `7z.exe` a `curl.exe` na zk-srv-file01, spojení na 203.0.113.145 |
| alena.kucerova, jana.mala, petr.svoboda | Ohrožené | Zpráva v doručené poště, bez kliknutí |
| filip.marek, hana.ruzickova | Ohrožené, nízké riziko | Zpráva v nevyžádané poště, bez kliknutí |
| tomas.kral@zelenakancelar.example | Související, prověřit zvlášť | Přihlášení z 198.51.100.23 už 2. 11. 19:32:18, tedy před phishingem |

## Zařízení

| Zařízení | Stav | Důkaz |
|---|---|---|
| zk-nb-07.zelenakancelar.example (10.20.1.17) | **Zasažené** | Word → PowerShell, 10 spojení na řídicí server |
| zk-srv-file01.zelenakancelar.example (10.20.0.10) | **Zasažené** | RDP ze zk-nb-07, archiv `zal.7z`, spojení na řídicí server |

## Zprávy, adresy a soubory

| Typ | Hodnota | Role |
|---|---|---|
| E-mail | NetworkMessageId `676e2ea5-8637-415d-9115-230b325df37b` | Phishing, 6 příjemců |
| Odesílatel | `fakturace@zelena-kancelar.example` | Podvodná adresa |
| Doména | `zelena-kancelar.example` | Napodobenina firemní domény |
| URL | `https://dokumenty.zelena-kancelar.example/faktura-2026-1187` | Odkaz z e-mailu |
| IP | 198.51.100.66 | Odesílací server phishingu |
| IP | 203.0.113.145 | Řídicí server |
| IP | 198.51.100.23 | Přihlášení ze Singapuru |
| Soubor | `faktura-2026-1187.docm`, SHA1 `0661fd5e4c42abbc34414e200d78f7fb0d041814` (bonus B) | Škodlivý dokument |
| Soubor | `zal.7z` na zk-srv-file01 | Archiv s daty |

## Co do seznamu nepatří

- `zk-sprava.exe` a jeho kódovaný PowerShell: nástroj správy zařízení.
- 192.0.2.10: běžná adresa, ze které se hlásí mnoho zaměstnanců.
- 198.51.100.107: přihlášení účtu lucie.horakova z Česka s MFA.
- 192.0.2.88: michal.urban v Německu, úspěšně a s MFA.
- `slevy-zdarma.example`: spam, žádná zpráva nedošla do doručené pošty.

## Co bys udělal dál

1. **Zařízení:** izoluj zk-nb-07 (**Isolate device**). U zk-srv-file01 se nejdřív domluv se správcem, je to sdílený server. Z obou zařízení stáhni investigation package.
2. **Účet lucie.horakova:** zakaž ho, odvolej relace, zkontroluj MFA zařízení, aplikace se souhlasem, role a Inbox rules. Heslo resetuj po vyšetření, když účet zakázat nejde, resetuj ho hned.
3. **Účet svc-zaloha:** zablokuj ho a se správcem ověř, co na něm závisí.
4. **Pošta:** v Exploreru najdi všech 6 kopií a odstraň je (soft delete, nebo hard delete). Ruční nápravu sleduj v **Action center**.
5. **Blokace:** doménu, URL a adresu 203.0.113.145 přidej mezi blokované.
6. **Účet tomas.kral:** předej k samostatnému vyšetření.
