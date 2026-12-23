# Řešení: návrh vrstev a retence

Pozor, tady je celé řešení. Výpočty jsou v [reseni.kql.md](reseni.kql.md), čísla po tabulkách v [navrh.csv](navrh.csv).

## 1. Vrstva a retence

| Tabulka | Vrstva | Analytics (dny) | Total (dny) | Proč |
|---|---|---|---|---|
| SigninLogs | Analytics | 90 | 365 | Běží nad ní pravidlo. Rok pro audit pokryje lake, v Analytics je 90 dnů uložení zdarma. |
| SecurityEvent | Analytics | 90 | 180 | Běží nad ní pravidlo. Dalších 90 dnů pro vyšetřování stačí v lake. |
| CommonSecurityLog | Lake | 0 | 730 | Největší objem, žádné pravidlo, hledá se jen při incidentu. Dva roky žádá směrnice. |
| Syslog | Analytics | 90 | 90 | Běží nad ní pravidlo a déle ji nikdo nepotřebuje. |
| OfficeActivity | Analytics | 90 | 365 | Běží nad ní pravidlo a ingest se neúčtuje. Rok pro audit pokryje lake. |
| MicrosoftGraphActivityLogs | Lake | 0 | 180 | Žádné pravidlo, jen dohledání po incidentu. |
| ThreatIntelIndicators | Analytics | 90 | 90 | Čte ji pravidlo. Do lake by stejně nešla: referenční stránka tabulky uvádí *Auxiliary / Lake table support: No*. |
| EmailEvents | Analytics | 90 | 90 | Pravidlo v Sentinelu ji spojuje se `SigninLogs`. Nad 30 dnů se platí ingest, uložení do 90 dnů je zdarma. |
| DeviceNetworkEvents | XDR | 30 | 30 | Hunting v Defenderu stačí a 30 dnů je v ceně licence. |
| DeviceProcessEvents | Lake | 0 | 365 | 30 dnů huntingu v Defenderu zůstává bez příplatku, archiv na rok drží lake. |

**Kde se dá rozhodnout jinak:**

- `MicrosoftGraphActivityLogs` je cloudový audit, který Microsoft řadí spíš k primárním datům. Jakmile nad ním chceš pravidlo, patří do Analytics (90 / 180). V cvičném příběhu přes Graph API opravdu útočník vypisoval uživatele a role.
- `CommonSecurityLog` s 90 / 730 je obhajitelný, pokud SOC pravidlo nad firewallem opravdu napíše a bude ho používat (úkol 5).
- `DeviceProcessEvents` potřebuje Analytics, kdyby ji četlo pravidlo v Sentinelu.

**Co obhájit nejde:** `SigninLogs`, `SecurityEvent`, `Syslog`, `OfficeActivity`, `ThreatIntelIndicators` nebo `EmailEvents` v Data Lake tier. Pravidla nad nimi by přestala fungovat.

## 2. Objemy v GB

| Veličina | Dnes | Můj návrh |
|---|---|---|
| Ingest do Analytics za 30 dnů | 1252,8 | 280,8 |
| z toho účtovaný | 1225,8 | 253,8 |
| Ingest jen do Data Lake za 30 dnů | 0 | 792 |
| Uložení v Analytics nad 90 dnů | 11 484 | 0 |
| Uložení jen v lake, nekomprimovaně | 0 | 16 495,5 |
| Uložení jen v lake, účtovaný objem (6:1) | 0 | 2749,25 |

Uložené objemy platí pro ustálený stav, kdy je celá retence naplněná.

## 3. Kontrola rizik

| Otázka | Odpověď |
|---|---|
| Které tabulky přepínáš na Data Lake tier a co nad nimi přestane fungovat? | `CommonSecurityLog`, `MicrosoftGraphActivityLogs`, `DeviceProcessEvents`. Nad daty v lake nefunguje alerting, analytics rules ani Restore. Podle CSV je žádné pravidlo nečte. Dotazy nad lake jsou pomalejší a platí se zvlášť podle nekomprimovaných prohledaných GB. |
| Co by SOC ztratil bez `CommonSecurityLog` v Analytics? | Možnost hlásit sken portů pravidlem (8 portů z `203.0.113.77`) a rychlý pohled na objem odeslaných dat (asi 46 MB). Spojení na řídicí server vidí dál `DeviceNetworkEvents`. |
| Který dnešní požadavek firma nesplňuje? | Dva roky u firewallu. Dnes má jen 365 dnů, přestože za rychlou vrstvu platí. |
| Která data v GB se dají snížit, aniž přijdeš o detekci? | 180 GB za 30 dnů u `DeviceNetworkEvents` a 11 484 GB uložených v Analytics nad 90 dnů. Přesun dalších 792 GB do lake žádné dnešní pravidlo nezastaví. |

Před uložením změny v portálu ještě ověř:

1. Že volbu **Data Lake tier** tabulka opravdu nabízí. U některých tabulek vrstvu změnit nejde.
2. Od kdy se data do lake zrcadlí. Historie z doby před onboardingem v něm není, zkrácení Analytics retention přitom platí okamžitě.
3. Že návrat `DeviceNetworkEvents` na 30 / 30 dnů neublíží ostatním tabulkám Defenderu. Dokumentace varuje, že reset obou hodnot na 30 dnů vypne konektor v Azure portal, a `EmailEvents` v Sentinelu dál potřebuješ.
4. Že sis Total nezkrátil omylem. Na vrácení máš 30 dnů.

## 4. Shrnutí pro vedení

> Pět zdrojů s pravidly v Sentinelu a indikátory hrozeb zůstávají v rychlé vrstvě na 90 dnů, firewall, Graph API a procesy ze zařízení jdou jen do levnějšího úložiště a síťová data Defenderu necháme v jeho vlastní retenci. Ingest do rychlé vrstvy klesne z 1252,8 na 280,8 GB za 30 dnů a logy z firewallu nově vydrží požadované dva roky. Zůstává riziko, že nad firewallem nepoběží pravidla v reálném čase, takže sken portů uvidíme až při vyšetřování.
