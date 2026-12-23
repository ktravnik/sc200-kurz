# Lab 06: řešení rozhodnutí

Pozor, tady je celé řešení. Důkazy najdeš v [reseni.kql.md](reseni.kql.md).

| Skupina | Čísla z CSV | Co to je | Opatření | Proč |
|---|---|---|---|---|
| A Password Spray | 1 | útok | `PLAYBOOK` | Účet `tomas.kral` je prolomený. Reakce sahá mimo Sentinel. |
| B SSH | 2, 3, 4, 5 | útok, hlášený čtyřikrát | `SUPPRESSION` | Dotaz je správný, opakuje se jen kvůli překryvu oken. |
| C Unwanted software | 6 | vyřešeno, zbývá úklid | `AUTOMATION` | Stačí vlastník a tag. Playbook by byl zbytečný. |
| D Neúspěšné přihlášení | 7, 14, 17, 19, 20, 25, 26 | 6× překlep, 1× útok (17) | `DOTAZ` | Práh 1 je chyba našeho pravidla. |
| E Inbox rule | 8 | útok | `PLAYBOOK` | Stejný účet jako A, útočník je ve schránce. |
| F Threat intelligence | 9, 15, 22, 27 | prošlý indikátor, v 15 a 22 i útok | `DOTAZ` | Pravidlo nehlídá platnost indikátoru. |
| G PowerShell, `system` | 10, 11, 16, 23 | šum | `TUNING` | Vestavěná detekce a známý interní nástroj. |
| H PowerShell, `lucie.horakova` | 12 | útok | `AUTOMATION` | Eskalovat a hned předat člověku. |
| I Custom network indicator | 13 | útok | `AUTOMATION` | Jako H, stejné zařízení. V alertu není účet, playbook pro účet nemá s čím pracovat. |
| J Mass download | 18 | útok | `PLAYBOOK` | Účet `lucie.horakova` používá cizí adresa. |
| K Not junk | 21 | pro SOC šum | `TUNING` | Vestavěná detekce, trvalé rozhodnutí. |
| L Unfamiliar sign-in | 24 | očekávané, dočasné | `AUTOMATION` | Výjimka potřebuje konec a záznam, proč se incident zavřel. |

U H a I je zařízení `zk-nb-07` napadené. Co s ním dál, řeší lab 10.

## Kde se nejčastěji chybuje

**G × H: stejný název.** Pravidlo na **Alert title** schová i alert 12, tedy začátek celého útoku.

**B: proč ne `DOTAZ`.** Vyšší práh by útok s 12 pokusy brzy přestal vidět. Kratší lookback by zase rozdělil útok na hranici dvou běhů. Druhá dobrá cesta je seskupení alertů do jednoho incidentu z labu 04: alerty zůstanou čtyři, incident bude jeden.

**B: co odmlka stojí.** Zastaví celé pravidlo, tedy i pro jiné adresy. Další útok uvidíš až se zpožděním. Odmlka by neměla být delší než lookback, jinak vznikne díra. I při stejné délce si ověř, kdy pravidlo po odmlce opravdu znovu poběží. Pokus rozdělený na hranici oken může zůstat pod prahem. Proto jsme odmlku v labu 04 u password spraye nechali vypnutou. Tady hlídá jediný server a tentýž útok, takže je přijatelná.

**F: proč ne `AUTOMATION`.** Automation rule by mohlo zavírat incidenty s adresou `192.0.2.143`. Alerty 15 a 22 ale obsahují i `203.0.113.145` a zavřely by se s nimi. Navíc by se problém vrátil s dalším prošlým indikátorem.

**L: proč ne `TUNING`.** Ladění je pro trvale známé chování. Automation rule má **Rule expiration** a zapíše důvod uzavření i komentář.

**C: proč nezavírat vše *Informational*.** Alerty z indikátorů s akcí Block a Warn mají také závažnost *Informational*. Plošné pravidlo by je zavřelo s lištou prohlížeče.

## Alert tuning pro skupinu G

- **Service source:** Microsoft Defender for Endpoint
- **Podmínky:** nadřazený proces `zk-sprava.exe` **AND** účet `system`. V portálu přidej i další vlastnosti nástroje, které nabídne, například cestu nebo hash. Samotný název souboru si může dát i útočník.
- **Akce:** **Hide alert**. Incident nevznikne, data zůstanou v `AlertInfo` a `AlertEvidence`. Kdo chce být opatrnější, začne s **Resolve alert**: alert i incident vzniknou jako vyřešené a dají se projít.
- **Nesmí schovat:** alert 12 ze zařízení `zk-nb-07`. Ověřil to druhý dotaz v úkolu 2.

## Alert tuning pro skupinu K

- **Akce:** **Resolve alert**, podmínka na název alertu nebo vybraný typ alertu.
- **Hide alert** nejde, platí jen pro Defender for Endpoint.
- **Set as behavior** nejde, nepodporuje Defender for Office 365.
- Kdyby firma používala **Phishing Triage Agent**, zkontroluj, že ladění nepotlačuje alerty, které má agent třídit. U alertu *Email reported by user as malware or phish* to Microsoft výslovně nedoporučuje.

## Bilance

| Skupina | Před | Po | Kam to jde |
|---|---|---|---|
| A, E, H, I, J | 5 | 5 | SOC |
| B | 4 | 1 | SOC |
| D | 7 | 1 | SOC (`svc-zaloha`) |
| F | 4 | 2 | SOC (`203.0.113.145`) |
| G | 4 | 0 | schované |
| C | 1 | 1 | helpdesk |
| K | 1 | 1 | vznikne jako vyřešený |
| L | 1 | 1 | automaticky zavřený |
| **Celkem** | **27** | **12** | **z toho SOC 9** |

Všech devět alertů pro SOC patří k útoku. Počítáme alerty, ne incidenty. Korelace může několik alertů spojit do jednoho incidentu.
