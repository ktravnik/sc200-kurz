# Lab 01: KQL základy

*Deset otázek nad realistickými logy smyšlené firmy. Začneš jedním filtrem a skončíš u dotazu, kterým analytik hledá uhodnuté heslo.*

## Cíl

Po labu napíšeš bez opisování dotaz, který vybere události podle času, spočítá je, seřadí a ukáže to podstatné. Navazuje na [lekci 02](../../lekce-02.md).

**Pokrytý cíl zkoušky:** *Identify threats by using Kusto Query Language (KQL)*, doména *Perform threat hunting* (20–25 %). Tady jen základy, `join`, `let` a `parse` procvičíš v labu 02.

| Procvičíš | V úkolech |
|---|---|
| `where` a `between` | 1–10 |
| `project` | 2, 3, 4, 10 |
| `top` a `sort` | 2, 3, 4, 6, 7, 9 |
| `extend` | 4, 10 |
| `summarize` | 5–10 |
| `bin` | 7 |

**Čas:** asi 60 minut. Úkoly 1–5 zaberou zhruba 20 minut, zbytek je na 6–10 a kontrolu.

## Co potřebuješ

- Přečtenou lekci 02.
- Soubor [`ukoly.kql`](ukoly.kql). Otevřeš ho v libovolném textovém editoru, dotazy si piš přímo do něj.
- Hru `Hra-SC-200.html` (offline), nebo účet Microsoft (online).

Pracuješ s třemi tabulkami smyšlené firmy Zelená kancelář s.r.o.:

| Tabulka | Jeden řádek je | Řádků | Sloupec s časem |
|---|---|---:|---|
| `EmailEvents` | e-mail pro jednoho příjemce | 76 | `Timestamp` |
| `SigninLogs` | jedno přihlášení nebo pokus o něj | 156 | `TimeGenerated` |
| `DeviceProcessEvents` | jeden spuštěný proces | 85 | `Timestamp` |

`SOLUTION-pribeh.md` ve složce `labs/data` zatím neotvírej, prozradil by ti celý příběh.

## Než začneš: čas v datech

Data jsou z **2. až 5. listopadu 2026** a časy jsou v **UTC**. `ago(1d)` počítá od aktuálního okamžiku, proto tu piš pevné období:

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02 00:00:00) .. datetime(2026-11-05 23:59:59))
| count
```

Dotaz vrátí 156, tedy celou tabulku. Obě krajní hodnoty do období patří. V dalším textu tomuhle rozsahu říkáme **celé období**.

## Krok za krokem

### Cesta A: offline ve hře

1. Otevři `Hra-SC-200.html` v prohlížeči a přejdi do KQL pískoviště. Tabulky už jsou nahrané.
2. Vlož zkušební dotaz z předchozí části a spusť ho tlačítkem **Spustit** nebo Ctrl+Enter (na Macu Cmd+Enter).
3. Vyšlo 156? Pokračuj úkolem 1. V editoru měj vždy jen jeden dotaz.
4. Hotový dotaz si zkopíruj do `ukoly.kql`.

Pískoviště umí jen cvičnou část KQL. Na tenhle lab stačí.

### Cesta B: online v Azure Data Exploreru

1. Otevři [vlastní free cluster](https://dataexplorer.azure.com/freecluster) nebo [cluster help s databází Samples](https://dataexplorer.azure.com/clusters/help/databases/Samples). Přihlas se účtem Microsoft, předplatné Azure nepotřebuješ.
2. Otevři `labs/data/data.kql` v textovém editoru. Pro každou tabulku je v něm jeden blok, který začíná `let NázevTabulky = datatable(` a končí řádkem `];`.
3. Zkopíruj do editoru dotazů **celý blok tabulky, kterou úkol používá**:

   | Tabulka | Řádky v `data.kql` |
   |---|---|
   | `EmailEvents` | 3–80 |
   | `SigninLogs` | 102–259 |
   | `DeviceProcessEvents` | 260–346 |

4. Hned na další řádek pod `];` napiš dotaz. **Nenechávej mezi nimi prázdný řádek.** Mezi `let` a zbytkem dotazu být nesmí.
5. Klikni do dotazu a stiskni **Run** nebo Shift+Enter. Zkušební dotaz má vrátit 156.
6. U dalšího úkolu nad stejnou tabulkou nech blok `let` být a vyměň jen dotaz pod ním.

Takhle vypadá stavba, řádky s daty jsou zkrácené:

```text
let SigninLogs = datatable(TimeGenerated:datetime, ...)[
  ... řádky s daty ...
];
SigninLogs
| where ...
```

Tabulka z `let` existuje jen v tom jednom dotazu. Do clusteru se nic neuloží.

## Úkoly

Zkus každý úkol nejdřív sám. Po pěti minutách bez pokroku otevři nápovědu, řešení až nakonec.

### Rozcvička: jeden nebo dva operátory

**1. Kolik e-mailů?** (`EmailEvents`)
Kolik řádků má tabulka za 3. listopadu 2026? Výsledek je jedno číslo.

<details><summary>Nápověda</summary>

Filtruj sloupec `Timestamp` od `00:00:00` do `23:59:59` toho dne. Na konec dej operátor `count`, bez závorek.

</details>

**2. Co neskončilo v doručené poště?** (`EmailEvents`)
Za celé období najdi e-maily, které mají v `DeliveryAction` něco jiného než `Delivered`. Ukaž `Timestamp`, `SenderFromAddress`, `RecipientEmailAddress`, `DeliveryAction` a `ThreatTypes`, od nejstaršího.

<details><summary>Nápověda</summary>

„Nerovná se“ se píše `!=`. Sloupce vybere `project`. Výchozí směr řazení je `desc`, tady potřebuješ `asc`.

</details>

**3. Pět nejnovějších přihlášení** (`SigninLogs`)
Za celé období ukaž pět nejnovějších záznamů a u nich `TimeGenerated`, `UserPrincipalName`, `IPAddress`, `Location` a `ResultType`.

<details><summary>Nápověda</summary>

`take 5` nestačí, protože neřadí. Potřebuješ `top 5 by ...`.

</details>

**4. Kdo spustil PowerShell a kolik bylo u nás hodin?** (`DeviceProcessEvents`)
Za celé období najdi spuštění `powershell.exe` tak, aby nezáleželo na velikosti písmen. Přidej sloupec `MistniCas`, tedy UTC plus jedna hodina (v listopadu platí v Česku zimní čas). Ukaž `MistniCas`, `DeviceName`, `AccountName`, `InitiatingProcessFileName` a `ProcessCommandLine`, od nejstaršího.

<details><summary>Nápověda</summary>

Porovnání bez ohledu na velikost písmen je `=~`. K času můžeš přičíst interval: `extend MistniCas = Timestamp + 1h`. Pozor na pořadí: po `project` už `Timestamp` neexistuje, pokud ho nevyjmenuješ. Řaď tedy podle `MistniCas`.

</details>

### Počítání: summarize

**5. Kam pošta teče?** (`EmailEvents`)
Za celé období spočítej e-maily pro každou kombinaci `EmailDirection` a `DeliveryAction`. Sloupec s počtem pojmenuj `Pocet` a seřaď od nejvyššího.

<details><summary>Nápověda</summary>

Za `by` můžeš dát víc sloupců oddělených čárkou. Vlastní název: `Pocet = count()`.

</details>

**6. Odkud přicházejí neúspěšná přihlášení?** (`SigninLogs`)
Úspěch má v těchto datech `ResultType` rovný `"0"`. Za celé období spočítej ostatní záznamy podle `IPAddress` a ukaž tři adresy s nejvyšším počtem (`Neuspesne`).

<details><summary>Nápověda</summary>

`ResultType` je text, proto uvozovky: `ResultType != "0"`. Nejdřív filtruj, potom `summarize`, nakonec `top 3 by`.

</details>

**7. Kdy to bylo?** (`SigninLogs`)
Stejná neúspěšná přihlášení rozděl po hodinách. Sloupce pojmenuj `Hodina` a `Neuspesne` a seřaď je jako časovou osu. Která hodina vyčnívá?

<details><summary>Nápověda</summary>

`summarize Neuspesne = count() by Hodina = bin(TimeGenerated, 1h)`. Hodiny, ve kterých se nic nestalo, ve výsledku chybí.

</details>

### Lov: skládání dohromady

**8. Jedna adresa, hodně účtů** (`SigninLogs`)
Najdi IP adresy, ze kterých se za celé období neúspěšně přihlašovalo **aspoň pět různých účtů**. Ukaž `IPAddress`, `Pokusy`, `Ucty`, `Poprve` a `Naposledy`.

<details><summary>Nápověda</summary>

Různé účty spočítá `dcount(UserPrincipalName)`, krajní časy `min()` a `max()`. Druhý `where` patří až za `summarize`, protože filtruje hotové počty.

</details>

**9. Co spouští Word?** (`DeviceProcessEvents`)
Za celé období vyber procesy, které spustil `winword.exe`. Pro každý `FileName` ukaž počet spuštění (`Pocet`) a počet různých zařízení (`Zarizeni`). Seřaď od **nejvzácnějšího**.

<details><summary>Nápověda</summary>

`FileName` je nový proces, `InitiatingProcessFileName` ten, který ho spustil. Filtruješ podle druhého, seskupuješ podle prvního.

</details>

**10. Povedlo se to někomu?** (`SigninLogs`)
Dvě části:

- **a)** Pro každou `IPAddress` spočítej za celé období `Pokusy`, `Neuspesne`, `Uspesne` a `Ucty` (různé účty). Nech jen adresy, které mají aspoň 10 neúspěchů **a zároveň** aspoň jeden úspěch.
- **b)** Vezmi adresu z části a) a zjisti, který účet se z ní přihlásil úspěšně. Ukaž `TimeGenerated`, `UserPrincipalName`, `AppDisplayName` a `AuthenticationRequirement`.

<details><summary>Nápověda 1</summary>

Přidej pomocný sloupec: `extend Neuspech = iff(ResultType == "0", 0, 1)`. Funkce `iff` vrátí druhou hodnotu, když podmínka platí, jinak třetí.

</details>

<details><summary>Nápověda 2</summary>

Součet `sum(Neuspech)` je počet neúspěchů. Úspěchy dopočítáš dalším `extend` za `summarize`: `Uspesne = Pokusy - Neuspesne`.

</details>

## Jak poznáš, že je hotovo

- ☐ Všech deset dotazů proběhlo bez chyby a máš je v `ukoly.kql`.
- ☐ Počty řádků sedí s kontrolní tabulkou.
- ☐ Jednou větou řekneš, co se stalo 2. listopadu mezi druhou a třetí hodinou UTC.
- ☐ Bez nápovědy vysvětlíš, proč je v úkolu 8 `where` dvakrát.

<details><summary>Kontrolní tabulka (počty řádků, bez řešení)</summary>

| Úkol | Řádků ve výsledku |
|---|---:|
| 1 | 1 |
| 2 | 5 |
| 3 | 5 |
| 4 | 9 |
| 5 | 4 |
| 6 | 3 |
| 7 | 13 |
| 8 | 1 |
| 9 | 2 |
| 10a | 1 |
| 10b | 1 |

</details>

Potom porovnej svoje dotazy s [řešením](solution/reseni.kql.md). Jiný zápis se stejným výsledkem je v pořádku.

## Když to nejde

| Co vidíš | Co zkontrolovat |
|---|---|
| Neznámá tabulka nebo sloupec | Velikost písmen: `SigninLogs`, ne `signinlogs`. Online: máš nad dotazem blok `let` správné tabulky? |
| Prázdný výsledek | Rok 2026 a měsíc 11 v `datetime(...)`. Nezůstalo v dotazu `ago()`? |
| Sloupec po `summarize` neexistuje | Dál projde jen to, co je v `summarize`. |
| Čas neexistuje | `SigninLogs` má `TimeGenerated`, zbylé dvě tabulky `Timestamp`. |
| Online chyba hned na začátku | Prázdný řádek mezi `];` a dotazem, nebo chybějící část bloku `let`. |

## Zdroje

- [Common Tasks With KQL for Microsoft Sentinel](https://learn.microsoft.com/en-us/kusto/query/tutorials/common-tasks-microsoft-sentinel?view=microsoft-sentinel)
- [Learn Common Operators](https://learn.microsoft.com/en-us/kusto/query/tutorials/learn-common-operators?view=microsoft-fabric)
- [summarize](https://learn.microsoft.com/en-us/kusto/query/summarize-operator?view=microsoft-fabric), [top](https://learn.microsoft.com/en-us/kusto/query/top-operator?view=microsoft-fabric), [extend](https://learn.microsoft.com/en-us/kusto/query/extend-operator?view=microsoft-fabric)
- [Explore Sample Data (cluster help)](https://learn.microsoft.com/en-us/azure/data-explorer/web-ui-samples-query)
