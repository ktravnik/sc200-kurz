# Karty hypotéz: řešení

Čísla úkolů odkazují na [reseni.kql.md](reseni.kql.md). Tvoje formulace budou jiné, důležité je, aby šla hypotéza vyvrátit.

## H1: Některé zařízení se pravidelně ozývá řídicímu serveru útočníka

| Pole | Odpověď |
|---|---|
| Co čekám v datech, když platí | Jeden stroj, jedna veřejná adresa, stejné mezery mezi spojeními. |
| Co by ji vyvrátilo | Žádná dvojice se neopakuje pravidelně, nebo se tak chová známá služba používaná celou firmou. |
| Baseline: co je běžné | Čtyři veřejné adresy, na každou chodí 6 až 8 zařízení přes Outlook, Teams nebo Edge (1a). |
| Nález | `zk-nb-07` → `203.0.113.145`, 10 spojení po 30 minutách, 3. 11. 08:42:18–13:12:05, proces `powershell.exe` (1b). |
| Nevinné vysvětlení a proč (ne)sedí | Kontrola aktualizací. Nesedí: adresa má aktivní indikátor `c2` s jistotou 90 a volá ji PowerShell s kódovaným příkazem (1c). |
| Verdikt | **Potvrzená** |
| Další krok | Hledat další stroje se stejnou adresou, viz H3 a úkol 4. |

Adresa `192.0.2.143` nález není: indikátor vypršel 31. 10. 2026 a chodí na ni osm zařízení prohlížečem.

## H2: Někdo se přihlašuje cizím heslem z místa, odkud daný člověk nepracuje

| Pole | Odpověď |
|---|---|
| Co čekám v datech, když platí | Úspěšné přihlášení z nové země, bez MFA, z adresy mimo kancelář. |
| Co by ji vyvrátilo | Všechna zahraniční přihlášení mají MFA a odpovídají cestám zaměstnanců. |
| Baseline: co je běžné | 93 z 99 úspěšných přihlášení je z Česka. Z kanceláří se MFA nevyžaduje, mimo ně ano (2a, 2c). |
| Nález | tomas.kral z `203.0.113.77` (NL) a `198.51.100.23` (SG), lucie.horakova z `198.51.100.23` (SG), vše bez MFA (2d). |
| Nevinné vysvětlení a proč (ne)sedí | Služební cesta. Sedí u michal.urban (DE, vždy MFA). U Tomáše a Lucie ne: společná adresa, pravidlo ve schránce, stažení 24 souborů (2e). |
| Verdikt | **Potvrzená** pro dva účty, u třetího nevinné vysvětlení |
| Další krok | Ověřit cestu u Michala Urbana. Z dotazu 2d udělat návrh detekce. |

## H3: Z firmy odešel neobvykle velký objem dat

| Pole | Odpověď |
|---|---|
| Co čekám v datech, když platí | Spojení ven, které je řádově větší než ostatní. |
| Co by ji vyvrátilo | Největší spojení jsou blízko běžného maxima, nebo vedou do známého úložiště záloh. |
| Baseline: co je běžné | 47 povolených spojení, medián 38 913 B, 95. percentil 86 841 B (3a). |
| Nález | `10.20.0.10` (`zk-srv-file01`) → `203.0.113.145`, 46 310 244 B, 4. 11. 10:40:31, 1190,1násobek mediánu (3b). |
| Nevinné vysvětlení a proč (ne)sedí | Záloha pod účtem `svc-zaloha`. Nesedí: nástroj `curl.exe`, cíl je řídicí server z H1 a předtím vznikl archiv `zal.7z` podobné velikosti (3c, 3d). |
| Verdikt | **Potvrzená**. Obsah přenosu data neukazují, archiv je nejpravděpodobnější. |
| Další krok | Přidat `zk-srv-file01` k incidentu: v žádném alertu není (úkol 4). |

## Co lov přinesl navíc

Alerty znaly notebook `zk-nb-07` i oba účty. Neznaly souborový server. Nový nález je tedy jeden, ale mění rozsah celého incidentu.
