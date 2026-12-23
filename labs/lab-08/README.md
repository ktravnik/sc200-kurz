# Lab 08: Retence a náklady

*Navazuje na lekci 08. Deset tabulek, jeden přeplněný workspace a ty rozhodneš, co kde a jak dlouho zůstane.*

> **Cíl:** Pro každou tabulku zvolíš vrstvu a retenci, zdůvodníš je a spočítáš, kolik GB to znamená. Bez peněz: ceny se liší a mění, objemy si ověříš sám.

- **Cíl zkoušky:** *Manage data retention for XDR and Microsoft Sentinel tables, including Analytics, Data lake, and XDR tiers*
- **Doména:** *Manage a security operations environment* (40–45 %)
- **Čas:** asi 75 minut

## O co jde

Zelená kancelář s.r.o. posílá všechno do rychlé vrstvy Sentinelu a drží to tam rok. Vedení chce objem snížit. SOC nechce přijít o detekce a audit potřebuje část dat dlouho.

Situace je zjednodušená:

- Všech deset tabulek je dnes v **Analytics tier**, Analytics i Total retention mají 365 dnů.
- Workspace je připojený k Defender portal i k data lake.
- Firma **nemá** ISOC. U dat Defenderu má tedy v ceně 30 dnů, ne 90.
- Objemy v `tabulky.csv` jsou **smyšlené**. S počtem řádků ve cvičných datech nesouvisejí.

## Co potřebuješ

- přečtenou lekci 08, hlavně části 4 až 6
- [tabulky.csv](tabulky.csv): tabulky, objemy v MB za den a požadavky
- [navrh.md](navrh.md): formulář; zkopíruj si ho třeba jako `muj-navrh.md`
- [vypocet.kql](vypocet.kql): hotový výpočet, do kterého doplníš svůj návrh
- kalkulačku, nebo tabulkový procesor

CSV odděluje hodnoty čárkou. Český Excel ho dvojklikem otevře v jednom sloupci, proto použij **Data > Z textu/CSV** a kódování UTF-8.

Předplatné Azure nepotřebuješ.

### Offline cesta

Otevři `Hra-SC-200.html` a v ní pískoviště KQL. Tabulky pro úkol 4 už jsou nahrané. Pro úkoly 2, 3 a 5 vlož celý obsah `vypocet.kql`.

### Online cesta

1. Otevři https://dataexplorer.azure.com/freecluster (vlastní cluster zdarma), nebo cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples. Přihlas se účtem Microsoft.
2. **Úkoly 2, 3 a 5:** vlož `vypocet.kql` a spusť ho. Data má v sobě, nic dalšího nepotřebuje.
3. **Úkol 4:** v `labs/data/data.kql` najdi `let CommonSecurityLog = datatable(` a zkopíruj celý blok až po jeho konec `];`. Stejně zkopíruj `let DeviceNetworkEvents = datatable(`. Bloky vlož do editoru a hned pod ně napiš dotaz, bez prázdného řádku mezi nimi. Před spuštěním označ všechno dohromady.

**Pozor na čas:** cvičná data jsou z 2.–5. 11. 2026. Piš proto pevná data, ne `ago()`:

```kql
CommonSecurityLog
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Má vyjít **67**. Jestli ano, máš data správně.

## Pravidla výpočtu

| Co počítáš | Jak |
|---|---|
| GB za den | MB za den / 1000 (Sentinel měří GB jako 10⁹ bajtů) |
| Ingest za 30 dnů | GB za den × 30 |
| Uložení v Analytics nad 90 dnů | GB za den × (Analytics − 90), jen když je Analytics delší než 90 |
| Uložení jen v lake | GB za den × (Total − Analytics); u Data Lake tier je Analytics 0 |
| Účtovaný objem v lake | předchozí číslo / 6 (komprese 6:1) |
| XDR default tier | všude 0, je v ceně licence |

Příklad: tabulka s 3000 MB za den, Analytics 90 a Total 180 dnů. Ingest je 3 × 30 = **90 GB** za 30 dnů. V lake navíc leží 3 × (180 − 90) = **270 GB**, účtuje se 270 / 6 = **45 GB**.

Uložené objemy platí pro **ustálený stav**, tedy až se retence celá naplní.

## Úkoly

### Úkol 1: Vyber vrstvu a retenci (25 minut)

Projdi `tabulky.csv` řádek po řádku a vyplň část 1 formuláře. U každé tabulky si polož tři otázky:

1. Čte ji nějaké pravidlo v Sentinelu?
2. Jak dlouho ji kdo potřebuje?
3. Je to tabulka Defenderu, které stačí 30 dnů v ceně licence?

```mermaid
flowchart TD
    A["Tabulka z CSV"] --> B{"Čte ji pravidlo<br/>v Sentinelu?"}
    B -->|"ano"| C["Analytics 90 dnů<br/>Total podle požadavku"]
    B -->|"ne"| D{"Je z Defender XDR?"}
    D -->|"ne"| E["Data Lake tier<br/>Retention podle požadavku"]
    D -->|"ano"| F{"Stačí 30 dnů?"}
    F -->|"ano"| G["XDR default tier"]
    F -->|"ne"| E
```

Diagram je pomůcka pro tenhle lab, ne pravidlo Microsoftu.

<details><summary>Nápověda 1: proč zrovna 90 dnů v Analytics</summary>

Ve workspace se Sentinelem je prvních 90 dnů uložení zdarma. Kratší doba na uložení nic neušetří, delší už se platí. Rok pro audit pokryje Total retention.

</details>

<details><summary>Nápověda 2: Total není přídavek</summary>

Audit chce rok, v Analytics máš 90 dnů. Total je 365, ne 275. Jen v lake pak data leží 365 − 90 = 275 dnů.

</details>

<details><summary>Nápověda 3: tři tabulky Defenderu, tři různé výsledky</summary>

- `EmailEvents` čte pravidlo v Sentinelu a potřebuje 90 dnů.
- `DeviceNetworkEvents` nikdo nepotřebuje déle než 30 dnů.
- `DeviceProcessEvents` chce archiv, ale ne pravidla. Data Defenderu můžeš poslat jen do lake a 30 dnů v advanced hunting ti zůstane.

</details>

### Úkol 2: Spočítej dnešní stav (10 minut)

1. Spočítej na kalkulačce řádek `CommonSecurityLog`: ingest za 30 dnů a uložení v Analytics nad 90 dnů.
2. Spusť `vypocet.kql` beze změny a porovnej.
3. Zapni součet (smaž `//` u posledních dvou řádků) a zapiš sloupec „Dnes“ do části 2 formuláře.

<details><summary>Nápověda</summary>

18 000 MB je 18 GB za den. Analytics nad 90 dnů znamená 365 − 90 = 275 dnů. Pro firewall ti má vyjít 540 GB a 4950 GB.

</details>

### Úkol 3: Spočítej svůj návrh (10 minut)

1. Ve `vypocet.kql` přepiš u každé tabulky poslední tři hodnoty podle svého návrhu.
2. Zapiš součty do sloupce „Můj návrh“.
3. Zkontroluj, že se žádná data neztratila: ingest do Analytics + ingest do lake + ingest tabulek, které jsi nechal v XDR, se musí rovnat dnešnímu ingestu.

<details><summary>Nápověda</summary>

U `"Lake"` napiš Analytics 0, jinak vyjde málo GB v lake. U `"XDR"` napiš 30 a 30. Text vrstvy musí sedět přesně včetně velkých písmen.

</details>

### Úkol 4: Co ztratíš, když firewall přesuneš (15 minut)

`CommonSecurityLog` je největší tabulka a svádí k přesunu. Ověř na cvičných datech, co by SOC bez ní v Analytics neviděl:

1. **Řídicí server** `203.0.113.145`: kolik spojení na něj má `CommonSecurityLog` a kolik `DeviceNetworkEvents`?
2. **Odeslaná data:** kolik bajtů odešlo na tuto adresu a odkud? Umí to říct i `DeviceNetworkEvents`?
3. **Sken portů:** která adresa zkoušela aspoň 5 různých portů? Najdeš ho i jinde?

<details><summary>Nápověda 1: názvy sloupců</summary>

`CommonSecurityLog` má `TimeGenerated`, `SourceIP`, `DestinationIP`, `DestinationPort` a `SentBytes`. `DeviceNetworkEvents` má `Timestamp` a `RemoteIP`.

</details>

<details><summary>Nápověda 2: kostra dotazu na sken</summary>

`summarize Portu = dcount(DestinationPort) by SourceIP` a za ním `where Portu >= 5`.

</details>

### Úkol 5: Co když SOC chce pravidlo (5 minut)

SOC po úkolu 4 žádá pravidlo na sken portů nad firewallem. Dva roky uchování platí dál. Co nastavíš a o kolik GB za 30 dnů stoupne ingest do Analytics?

<details><summary>Nápověda</summary>

Pravidlo potřebuje data v Analytics tier. Dlouhé uchování zařídí Total. Přepiš jediný řádek ve `vypocet.kql`.

</details>

### Úkol 6: Dokonči formulář (10 minut)

Vyplň části 3 a 4. Shrnutí pro vedení má mít tři věty a žádnou korunu.

## Máš-li Sentinel (nepovinné)

1. V Defender portal otevři **Setup & Configuration > Data management > Data & connectors** a záložku **Tables**. K prohlížení stačí například **Log Analytics Reader**.
2. Vyber tabulku, otevři **Retention** a zapiš si obě hodnoty. Panel zavři **bez uložení**.
3. Ve workspace spusť poslední dotaz z řešení nad tabulkou `Usage`. Ukáže skutečné objemy tvých tabulek.

Onboarding do data lake kvůli labu nespouštěj. Poplatky za lake platí i během free trialu.

## Hotovo, když

- ☐ všech 10 tabulek má vrstvu, obě retence a důvod
- ☐ žádná tabulka, kterou čte pravidlo v Sentinelu, není v Data Lake tier
- ☐ dnešní ingest ti vyšel 1252,8 GB za 30 dnů a uložení v Analytics nad 90 dnů 11 484 GB
- ☐ kontrolní součet z úkolu 3 sedí
- ☐ umíš jednou větou říct, o co SOC přijde bez firewallu v Analytics
- ☐ ve shrnutí jsou GB, ne vymyšlené ceny

Pak porovnej s [solution/navrh.md](solution/navrh.md), [solution/reseni.kql.md](solution/reseni.kql.md) a [solution/navrh.csv](solution/navrh.csv). Jiná volba není chyba, pokud splní požadavek, nezastaví pravidlo a umíš ji obhájit.
