# Lab 12: Lov a hypotézy

*Navazuje na lekce [21](../../lekce-21.md) a [22](../../lekce-22.md). Alerty už někdo vyřešil. Ty teď zjistíš, co v nich chybělo.*

> **Cíl:** Ověříš v datech tři hypotézy, pokaždé podle baseline. Důkazy zapíšeš jako bookmarks, navrhneš jednu summary rule a jeden KQL job a stejný lov zopakuješ v notebooku.

**Pokryté cíle zkoušky**, doména *Perform threat hunting* (20–25 %):

- *Create and monitor hunting queries* (hypotéza, dotaz, bookmarks)
- *Interpret Threat intelligence in Microsoft Defender XDR* (čtení indikátoru: platnost a jistota)
- *Create and manage KQL jobs in Data lake* (návrh)
- *Create and manage Summary rule tables for querying* (návrh)
- *Hunt for threats by using Notebooks* (základ v Pythonu; připojení k MCP serveru je jen v lekci 22)

**Čas:** asi 2 hodiny. Úkoly 1–5 zaberou zhruba 75 minut, notebook můžeš nechat na jindy.

## O co jde

**Hypotéza** je domněnka, kterou data můžou potvrdit, nebo vyvrátit. „Něco je divné“ hypotéza není. „Některý počítač se pravidelně ozývá cizímu serveru“ ano.

**Baseline** je popis běžného stavu. Bez ní nepoznáš, jestli je deset spojení hodně, nebo málo. Proto má každá hypotéza stejný postup:

1. Napiš hypotézu a **předem** i to, co by ji vyvrátilo.
2. Změř, co je běžné.
3. Najdi, co se vymyká.
4. Hledej nevinné vysvětlení. Teprve když nesedí, máš nález.

| | Hypotéza | Tabulky |
|---|---|---|
| **H1** | Některé zařízení se pravidelně ozývá řídicímu serveru útočníka. | `DeviceNetworkEvents`, `ThreatIntelIndicators` |
| **H2** | Někdo se přihlašuje cizím heslem z místa, odkud daný člověk nepracuje. | `SigninLogs`, `OfficeActivity` |
| **H3** | Z firmy odešel neobvykle velký objem dat. | `CommonSecurityLog`, `DeviceNetworkEvents`, `DeviceFileEvents` |

## Co potřebuješ

- přečtené lekce 21 a 22, z KQL `summarize`, `join` a `let`
- [ukoly.kql](ukoly.kql): zadání a kostry dotazů
- [hypotezy.md](hypotezy.md): karty hypotéz
- [zalozky.md](zalozky.md): formulář na bookmarks
- [navrh-uloh.md](navrh-uloh.md): formulář na summary rule a KQL job
- [lov.ipynb](lov.ipynb): notebook, stačí Python 3 bez dalších knihoven na data
- jednu ze dvou cest níže

Licenci ani předplatné nepotřebuješ. Soubor `SOLUTION-pribeh.md` ve složce `labs/data` nech zavřený, dokud nebudeš hotový.

### Offline cesta

1. Otevři `Hra-SC-200.html` a v ní pískoviště KQL. Tabulky už jsou nahrané.
2. Vlož jeden dotaz a spusť ho.

### Online cesta

1. Otevři https://dataexplorer.azure.com/freecluster (vlastní cluster zdarma), nebo cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples. Přihlas se účtem Microsoft.
2. V `labs/data/data.kql` zkopíruj celý blok `let` každé tabulky, kterou dotaz používá:

   | Tabulka | Řádky v `data.kql` | Úkoly |
   |---|---|---|
   | `SigninLogs` | 102–259 | 2, 6 |
   | `DeviceNetworkEvents` | 347–422 | 1, 3, 4 |
   | `DeviceFileEvents` | 466–511 | 3 |
   | `OfficeActivity` | 512–579 | 2 |
   | `CommonSecurityLog` | 757–825 | 3, 5 |
   | `ThreatIntelIndicators` | 860–873 | 1 |
   | `AlertEvidence` | 884–901 | 4 |

3. Hned pod poslední `];` napiš dotaz, bez prázdného řádku mezi nimi.
4. Označ bloky i dotaz a spusť.

### Čas v dotazech

Data jsou z 2.–5. 11. 2026, `ago()` by je proto v ostrém nástroji minulo. Piš pevné období. Na začátek si ověř, že data vidíš:

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Má vyjít **156**. Tabulky `Device…` a `AlertEvidence` mají čas ve sloupci `Timestamp`, ostatní tady použité v `TimeGenerated`.

## Úkoly

### Úkol 0: Karty hypotéz (10 minut)

Otevři [hypotezy.md](hypotezy.md) a u všech tří hypotéz vyplň první dva řádky: co čekáš v datech a co by hypotézu vyvrátilo. Udělej to **před** prvním dotazem. Jinak si vyvrácení přizpůsobíš tomu, co najdeš.

### Úkol 1: H1, ozývá se někdo útočníkovi? (20 minut)

1. **Baseline:** ke každé veřejné adrese a procesu spočítej spojení a různá zařízení. Které adresy používá polovina firmy a které jediný stroj?
2. **Rytmus:** najdi dvojici zařízení a adresa s aspoň pěti spojeními. Jaká je průměrná mezera? V kolika různých půlhodinách se ozvala?
3. **Threat intelligence:** porovnej adresy s `ThreatIntelIndicators`. Vyjdou dvě. Proč je nálezem jen jedna z nich?

<details><summary>Nápověda 1: baseline</summary>

Veřejné adresy poznáš podle `RemoteIPType == "Public"`. Seřaď vzestupně podle počtu zařízení: vzácné věci budou nahoře.

</details>

<details><summary>Nápověda 2: rytmus</summary>

- Průměrná mezera je doba od prvního do posledního spojení dělená počtem **mezer**, tedy `Spojeni - 1`.
- `datetime_diff("second", Posledni, Prvni)` vrátí celé sekundy. Děl číslem `60.0`, ne `60`, jinak přijdeš o desetinná místa.
- `dcount(bin(Timestamp, 30m))` spočítá různé půlhodiny.

</details>

<details><summary>Nápověda 3: indikátory</summary>

Adresa je v `ObservableValue`, když `ObservableKey` je `ipv4-addr:value`. Přečti si `IsActive`, `ValidUntil`, `Confidence` a `Tags`. Pak se vrať k baseline: kolik zařízení na adresu chodí a čím?

</details>

### Úkol 2: H2, kdo se hlásí cizím heslem? (20 minut)

1. **Baseline:** spočítej úspěšná přihlášení podle země: kolik jich je, kolika účtů a kolik bylo bez MFA.
2. Vypiš účty s úspěšným přihlášením odjinud než z Česka, s adresou, časem a způsobem ověření.
3. Lákavá zkratka: „Hledej úspěšná přihlášení bez MFA.“ Kolik jich je? Co ti to říká o baseline?
4. Spoj dvě slabé stopy: přihlášení bez MFA **a zároveň** mimo adresy kanceláří `192.0.2.10` a `192.0.2.20`.
5. Jedna adresa patří dvěma lidem. Co z ní dělali v `OfficeActivity`?

<details><summary>Nápověda 1: úspěch a MFA</summary>

`ResultType` je text, úspěch je `"0"`. Přihlášení bez MFA má `AuthenticationRequirement == "singleFactorAuthentication"`.

</details>

<details><summary>Nápověda 2: nevinné vysvětlení</summary>

Jeden člověk se hlásí z Německa. Má ale tři přihlášení ze stejné adresy ve dvou dnech a pokaždé s MFA. Jak by to vypadalo na služební cestě a jak u ukradeného hesla?

</details>

### Úkol 3: H3, odešla z firmy data? (15 minut)

1. **Baseline:** vezmi povolená spojení z vnitřní sítě (`SourceIP` začíná `10.20.`). Kolik jich je, jaký je medián `SentBytes`, 95. percentil a maximum?
2. Zvol práh a vypiš spojení nad ním. Kolikrát je nález větší než medián?
3. Kdo a čím data poslal? Hledej v `DeviceNetworkEvents` podle cílové adresy.
4. Co se dělo na stejném stroji předtím? Projdi `DeviceFileEvents`.

<details><summary>Nápověda</summary>

- Medián je `percentile(SentBytes, 50)`. Průměr tu nepoužívej, jediné obří spojení ho posune.
- Adresa z firewallu `10.20.0.10` patří zařízení, které v `DeviceNetworkEvents` najdeš přes `LocalIP`.
- Porovnej velikost archivu s počtem odeslaných bajtů.

</details>

### Úkol 4: Co alerty neviděly (10 minut)

Vypiš zařízení, která mluvila s řídicím serverem z H1, ale **nejsou v žádném alertu**. Potřebuješ `AlertEvidence` a `join kind=leftanti`.

Pak vyplň [zalozky.md](zalozky.md): tři bookmarks, ke každé hypotéze jeden řádek výsledku.

<details><summary>Nápověda</summary>

Zleva dej zařízení ze síťových událostí, zprava `distinct DeviceName` z důkazů. `leftanti` nechá jen levé řádky bez protějšku.

</details>

**V ostrém Sentinelu:** vytvořit bookmark jde podle podrobné stránky dokumentace jen v **Azure portal** (**Threat management > Hunting**). V Defender portal se existující jen zobrazují a v **Advanced hunting** nejsou. Aby šla záložka otevřít v investigation graph, potřebuje aspoň jednu mapovanou entitu.

### Úkol 5: Návrh summary rule (15 minut)

Firewall v ostré firmě zapisuje obrovské množství řádků. Chceš malou tabulku, která rychle odpoví, kdo kam posílá kolik dat.

1. Napiš dotaz, který sečte spojení a odeslané bajty po hodinách podle zdroje, cíle a akce firewallu.
2. Kolik řádků má souhrn a kolik původní tabulka? Proč je tu úspora malá?
3. Zeptej se **souhrnu**, kdo mluvil s řídicím serverem. Porovnej `count()` a součet mezisoučtů.
4. Vyplň první část [navrh-uloh.md](navrh-uloh.md). Která otázka z H1 by se souhrnem už nešla zodpovědět?

<details><summary>Nápověda</summary>

Souhrn si ulož do `let` a druhý dotaz piš nad ním. `count()` nad souhrnem počítá řádky souhrnu, ne spojení.

</details>

### Úkol 6: Návrh KQL jobu (15 minut)

H2 stojí na otázce „odkud ten člověk obvykle pracuje“. Čtyři dny na ni nestačí, chceš půl roku historie z data lake.

1. Napiš dotaz, který pro každý účet a zemi vrátí počet přihlášení, kolik z nich bylo bez MFA a první a poslední výskyt.
2. Vyzkoušej, k čemu je baseline dobrá: ber 2.–3. 11. jako historii a najdi, která kombinace účtu a země je 4.–5. 11. **nová**.
3. Proč dotaz nenašel Tomáše Krále? Co si z toho odneseš pro volbu období?
4. Vyplň druhou část [navrh-uloh.md](navrh-uloh.md) a připrav verzi pro portál.

<details><summary>Nápověda</summary>

- Konec dne 3. 11. zapiš jako `datetime(2026-11-04)`. `between` bere i krajní hodnotu, to tady nevadí.
- V portálu konec okna posuň: `now() - 15m`. Nová data dorazí do lake typicky do 15 minut.
- První a poslední výskyt ulož do vlastních sloupců. `TimeGenerated` starší než dva dny job při zápisu přepíše.

</details>

### Úkol 7: Notebook (25 minut)

[lov.ipynb](lov.ipynb) projde stejná data v Pythonu. Používá jen standardní knihovnu, hlavně modul `csv`.

1. Otevři soubor ve Visual Studio Code s rozšířeními **Python** a **Jupyter**, nebo v Jupyteru. K běhu notebooku potřebuje VS Code balíček `ipykernel`; když chybí, nabídne jeho instalaci.
2. Spouštěj buňky popořadě.
3. Doplň místa označená `DOPLŇ`. Kontrolní řádek pod každým úkolem vypíše `OK`, nebo `ještě ne`.

Notebook najde složku `labs/data` sám, pokud ho necháš uvnitř kurzu. Do dat nic nezapisuje. Na konci uloží `moje-zalozky.csv` do složky, ze které běží.

**Čím se liší od ostrého Sentinelu?** Tam notebook běží buď v Azure Machine Learning s knihovnou **MSTICPy**, nebo ve Visual Studio Code nad data lake s PySparkem. Tady se učíš jen postup.

### Bonus: Který graf otevřít

Na papíře, podle lekce 21. Ke každé otázce vyber hunting graph scénář:

1. Na co všechno je **přímo** napojený `zk-srv-file01`?
2. Vede cesta z `zk-nb-07` na `zk-srv-file01`?
3. Na která úložiště (storage accounts) by se dostal někdo, kdo ovládá `zk-srv-file01`?

<details><summary>Řešení bonusu</summary>

1. **Entity relationship map**: přímá spojení jedné entity, příchozí i odchozí.
2. **Paths between two entities**: začátek a cíl.
3. **Potential data exfiltration by device**: storage accounts, na které zařízení dosáhne.

Současný a možný budoucí dopad průniku ukáže **blast radius** v incident graph.

</details>

## Hotovo, když

- ☐ každá hypotéza má v kartě baseline, nález, nevinné vysvětlení a verdikt
- ☐ umíš říct, proč `192.0.2.143` ani přihlášení z Německa nejsou nález
- ☐ znáš zařízení, které mluvilo s řídicím serverem a není v žádném alertu
- ☐ máš tři bookmarks a každý má aspoň jednu entitu
- ☐ víš, proč se nad souhrnem píše `sum()`, a ne `count()`
- ☐ umíš jednou větou zdůvodnit, proč je H3 na summary rule a H2 na KQL job
- ☐ všechny kontroly v notebooku vypisují `OK`

Pak porovnej s řešením: [dotazy](solution/reseni.kql.md), [karty hypotéz](solution/hypotezy.md), [bookmarks](solution/zalozky.md), [návrh úloh](solution/navrh-uloh.md), [notebook](solution/lov.ipynb). Jiný práh nebo frekvence není chyba, pokud je umíš obhájit.

## Když to nejde

| Co vidíš | Co zkontrolovat |
|---|---|
| Prázdný výsledek | Rok 2026 a měsíc 11 v `datetime(...)`; `ResultType` je text, tedy `"0"`. |
| Neznámý sloupec `Timestamp` nebo `TimeGenerated` | Záměna: `Device…` a `AlertEvidence` mají `Timestamp`, ostatní `TimeGenerated`. |
| Neznámá funkce `prev()` | Pískoviště ji neumí. Rytmus spočítej přes první a poslední čas. |
| Online chyba hned na začátku | Prázdný řádek mezi `];` a dotazem, nebo chybí blok `let` druhé tabulky. |
| Notebook nenašel data | Přesunul jsi ho mimo složku kurzu. Vrať ho do `labs/lab-12`. |

## Zdroje

- [Hunting capabilities in Microsoft Sentinel](https://learn.microsoft.com/en-us/azure/sentinel/hunting)
- [Conduct end-to-end threat hunting with Hunts](https://learn.microsoft.com/en-us/azure/sentinel/hunts)
- [Hunt with bookmarks](https://learn.microsoft.com/en-us/azure/sentinel/bookmarks)
- [Aggregate data with summary rules](https://learn.microsoft.com/en-us/azure/sentinel/summary-rules)
- [Create jobs in the data lake](https://learn.microsoft.com/en-us/azure/sentinel/datalake/kql-jobs)
- [KQL jobs, summary rules, and search jobs](https://learn.microsoft.com/en-us/azure/sentinel/datalake/kql-jobs-summary-rules-search-jobs)
- [Hunting graph](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-graph)
