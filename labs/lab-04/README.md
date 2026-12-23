# Lab 04: Password spray jako analytické pravidlo

*Navazuje na lekci 12. Z dotazu uděláš pravidlo, které najde útok a nebude budit analytiky kvůli překlepům v hesle.*

> **Cíl:** Napíšeš a vyladíš dotaz nad `SigninLogs` a `SecurityEvent`. Pak k němu zvolíš práh, frekvenci, lookback, entity mapping a seskupení alertů a každou volbu obhájíš čísly z dat.

- **Cíl zkoušky:** *Configure and manage analytics rules in Microsoft Sentinel SIEM, including scheduled, near-real time (NRT), threat intelligence, and machine learning*. V labu procvičíš část **scheduled**.
- **Doména:** *Manage a security operations environment* (40–45 %)
- **Čas:** asi 90 minut

## O co jde

**Password spray** zkouší běžná hesla na mnoha účtech. Na jeden účet připadne jen pár pokusů, takže samotný účet nevypadá podezřele. Nápadná je až adresa, ze které pokusy chodí.

**Brute force** na jeden účet je opak: jeden účet a mnoho pokusů. V labu potkáš obojí a zjistíš, že jedno pravidlo na to nestačí.

## Co potřebuješ

- přečtenou lekci 12 a z KQL `where`, `summarize`, `bin()` a `let`
- formulář [pravidlo.md](pravidlo.md); zkopíruj si ho třeba jako `moje-pravidlo.md`
- jednu ze dvou cest níže

Předplatné Azure ani Sentinel nepotřebuješ. Pravidlo navrhneš na papíře a dotazy spustíš nad cvičnými daty.

### Offline cesta

Otevři `Hra-SC-200.html` a v ní pískoviště KQL. Tabulky už jsou nahrané, stačí psát dotaz.

### Online cesta

1. Otevři https://dataexplorer.azure.com/freecluster (vlastní cluster zdarma), nebo cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples. Přihlas se účtem Microsoft.
2. V `labs/data/data.kql` najdi `let SigninLogs = datatable(` a zkopíruj celý blok až po jeho konec `];`. Pro úkol 6 stejně zkopíruj `let SecurityEvent = datatable(`.
3. Blok vlož do editoru a hned pod něj napiš dotaz. Mezi blokem a dotazem nenech prázdný řádek.
4. Před spuštěním označ blok i dotaz dohromady.

**Pozor na čas:** data jsou z 2.–5. 11. 2026. Piš proto pevná data, ne `ago()`:

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Má vyjít **156**. Jestli ano, máš data správně a můžeš začít.

## Úkoly

### Úkol 1: Poznej data (10 minut)

Spočítej řádky v `SigninLogs` podle `ResultType` a `ResultDescription`. Rozhodni, které kódy patří ke zkoušení hesel a které ne.

<details><summary>Nápověda</summary>

- `summarize Pocet = count() by ResultType, ResultDescription`
- `ResultType` je text, proto `"0"` v uvozovkách. Nula je úspěch.
- U každého kódu se zeptej: co by viděl útočník, který střílí jména a hesla naslepo? Pozor na účty, které vůbec neexistují.

</details>

### Úkol 2: Najdi útočnou adresu (10 minut)

Pro každou `IPAddress` spočítej neúspěšné pokusy a různé účty. Která adresa vyčnívá?

<details><summary>Nápověda</summary>

- Vybrané kódy zapiš do seznamu: `let neuspech = dynamic(["50126", ...]);` a filtruj `where ResultType in (neuspech)`.
- Různé účty spočítá `dcount(UserPrincipalName)`.

</details>

### Úkol 3: Zvol okno a práh (20 minut)

1. Počítej totéž po hodinách. Zapiš si nejvyšší počet účtů u běžných adres a u útočné.
2. Zkrať okno na 15 minut a pak na 5 minut. Co se stane s počtem účtů u útočné adresy?
3. Zvol práh a zapiš ho do formuláře.

<details><summary>Nápověda 1: okno</summary>

`let okno = 1h;` a v `summarize` přidej `by IPAddress, Okno = bin(TimeGenerated, okno)`. Pak měníš jediné číslo.

</details>

<details><summary>Nápověda 2: práh</summary>

Práh patří mezi dvě čísla: nejvyšší běžnou hodnotu a hodnotu útoku. Nech si rezervu na obě strany. Těsně nad běžným provozem budeš mít falešné poplachy, těsně pod útokem ti unikne o něco menší spray.

</details>

### Úkol 4: Dotaz pro pravidlo (15 minut)

Napiš výsledný dotaz pro okno 2. 11. 02:00–03:00. Má vrátit **jeden řádek na adresu** a v něm:

- `TimeGenerated`, `IPAddress`, počet pokusů a počet účtů
- účty, ke kterým se z téže adresy někdo **úspěšně** přihlásil
- sloupec se závažností: vyšší, když je mezi pokusy úspěch

<details><summary>Nápověda</summary>

- Po `summarize` původní `TimeGenerated` zmizí. Vrátíš ho takto: `TimeGenerated = max(TimeGenerated)`.
- Úspěchy nesmíš odfiltrovat hned na začátku. Nech je v datech a počítej podmíněně: `countif()`, `dcountif()`, `make_set_if()`.
- Závažnost: `extend Zavaznost = iff(podmínka, "High", "Medium")`.

</details>

### Úkol 5: Frekvence, lookback a seskupení (15 minut)

Porovnej dvě nastavení:

- **varianta 1:** běh každou hodinu, lookback 1 hodina
- **varianta 2:** běh každých 15 minut, lookback 1 hodina

Útok trval od 02:10:02 do 02:53:27 a první uhodnuté heslo je z 02:36:53. Kolik alertů každá varianta vytvoří? Stihne některá zareagovat dřív než v 02:36:53? Kolik chceš incidentů?

<details><summary>Nápověda 1: počítání na papíře</summary>

Běh v 02:30 vidí události od 01:30 do 02:30, běh v 02:45 od 01:45 do 02:45. Vypiš si běhy, dokud v okně zůstává dost účtů. Scheduled pravidlo navíc startuje s vestavěným pětiminutovým zpožděním.

</details>

<details><summary>Nápověda 2: počítání v KQL</summary>

Každá událost patří do čtyř běhů. Sloupec s jejich seznamem vyrobí `range(bin(TimeGenerated, 15m) + 15m, bin(TimeGenerated, 15m) + 1h, 15m)`, `mv-expand` z něj udělá řádky.

</details>

<details><summary>Nápověda 3: seskupení</summary>

*Event grouping* skládá řádky výsledku do alertů, *alert grouping* skládá alerty do incidentů. Hledej, co mají všechny alerty jednoho útoku společné. To namapuj jako entitu.

</details>

### Úkol 6: SecurityEvent (15 minut)

1. Přenes dotaz na `SecurityEvent`: neúspěšné přihlášení je `EventID == 4625`, účet je v `TargetUserName`, adresa v `IpAddress` (pozor na malé „p“).
2. Najde pravidlo na spray něco?
3. Otoč logiku a hledej mnoho pokusů na jeden účet. Skončilo to úspěšným přihlášením (`4624`)?

<details><summary>Nápověda</summary>

- Nejdřív dotaz spusť bez prahu a podívej se na oba sloupce, pokusy i účty.
- Pro druhou logiku přidej účet za `by` a práh dej na počet pokusů.
- Úspěch dohledáš spojením (`join`) přes adresu a účet s podmínkou, že přišel až po posledním neúspěchu.

</details>

### Úkol 7: Dokonči formulář (5 minut)

Doplň zbytek [pravidlo.md](pravidlo.md) včetně entit, custom details a odpovědi na otázku, jaký spray by tvé pravidlo přehlédlo.

## Máš-li Sentinel (nepovinné)

1. V Defender portal otevři **Investigation & response > Detection > Analytics** a zvol **+Create > Scheduled query rule**. Potřebuješ roli **Microsoft Sentinel Contributor**.
2. Projdi průvodce podle formuláře. V dotazu nahraď řádek s `between` za `where TimeGenerated >= ago(1h)`, tedy za svůj lookback.
3. Na kartě **Set rule logic** spusť **Results simulation**. Ukáže výsledky, které by dotaz dal při posledních 50 bězích.
4. Cvičná data v Sentinelu nejsou, alert proto nečekej. Pravidlo po cvičení vypni nebo smaž.

## Hotovo, když

- ☐ dotaz z úkolu 4 vrátí přesně jeden řádek s adresou `203.0.113.77`
- ☐ práh nezachytí žádnou jinou adresu za celé čtyři dny
- ☐ víš, kolik alertů a kolik incidentů útok vytvoří ve tvém nastavení
- ☐ vysvětlíš, proč spray pravidlo nad `SecurityEvent` nic nevrátí, a máš dotaz, který tam útok najde
- ☐ ve formuláři není prázdné pole a u každé volby je důvod

Pak porovnej s [solution/reseni.kql.md](solution/reseni.kql.md) a [solution/pravidlo.md](solution/pravidlo.md). Jiný práh není chyba, pokud ho umíš obhájit.
