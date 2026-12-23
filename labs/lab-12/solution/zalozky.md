# Bookmarks: řešení

## Bookmark 1 (H1)

| Pole | Hodnota |
|---|---|
| Název | H1 zk-nb-07 se po 30 minutách ozývá 203.0.113.145 |
| Číslo úkolu s dotazem | 1b |
| Časový rozsah dotazu | 2026-11-02 00:00 až 2026-11-06 00:00 UTC |
| Řádek výsledku | zk-nb-07, 203.0.113.145, 10 spojení, 2026-11-03 08:42:18–13:12:05, průměr 30 minut |
| Entity mapping | Host = `DeviceName`, IP = `RemoteIP` |
| Tactics & Techniques | Command and Control, T1071.001 Web Protocols |
| Tags | H1, c2, zk-nb-07 |
| Notes | Deset spojení v deseti půlhodinách, proces powershell.exe. Adresa má aktivní indikátor c2, jistota 90. Jiná dvojice nemá víc než 3 spojení. Dál: najít další stroje se stejnou adresou. |

## Bookmark 2 (H2)

| Pole | Hodnota |
|---|---|
| Název | H2 lucie.horakova přihlášena ze Singapuru bez MFA |
| Číslo úkolu s dotazem | 2d |
| Časový rozsah dotazu | 2026-11-02 00:00 až 2026-11-06 00:00 UTC |
| Řádek výsledku | 2026-11-04 11:02:33, lucie.horakova@zelenakancelar.example, 198.51.100.23, SG, SharePoint Online |
| Entity mapping | Account = `UserPrincipalName`, IP = `IPAddress` |
| Tactics & Techniques | Initial Access, T1078 Valid Accounts |
| Tags | H2, bez-MFA, 198.51.100.23 |
| Notes | Stejnou adresu použil 2. 11. i účet tomas.kral. Mimo kanceláře má firma jinak vždy MFA. Po přihlášení staženo 24 souborů. Dál: zneplatnit relace a ověřit oba účty. |

## Bookmark 3 (H3)

| Pole | Hodnota |
|---|---|
| Název | H3 z 10.20.0.10 odešlo 46 MB na 203.0.113.145 |
| Číslo úkolu s dotazem | 3b |
| Časový rozsah dotazu | 2026-11-02 00:00 až 2026-11-06 00:00 UTC |
| Řádek výsledku | 2026-11-04 10:40:31, 10.20.0.10 → 203.0.113.145:443, 46 310 244 B |
| Entity mapping | IP = `SourceIP`, IP = `DestinationIP` |
| Tactics & Techniques | Exfiltration, T1041 Exfiltration Over C2 Channel |
| Tags | H3, exfiltrace, zk-srv-file01 |
| Notes | 1190,1násobek mediánu. Zdroj je zk-srv-file01, proces curl.exe, účet svc-zaloha. Osm minut předtím vznikl zal.7z podobné velikosti. Server není v žádném alertu! Dál: přidat ho k incidentu. |

Z řádku firewallu nejde namapovat Host, protože v něm jméno stroje není. Chceš-li ho, ulož bookmark z dotazu 3c.

## Kontrolní otázky

1. V **Azure portal**. V Defender portal se podle podrobné stránky dokumentace existující bookmarks jen zobrazují. Obecná stránka o lovu to omezení nezmiňuje, u zkoušky se drž podrobné.
2. Uloží se, ale v investigation graph ho neotevřeš, dokud mu entitu nedoplníš.
3. V tabulce `HuntingBookmark`.
4. Ne. Zmizí z karty **Bookmarks**, ale v tabulce zůstane a poslední záznam má **SoftDelete** = **true**.
