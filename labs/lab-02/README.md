# Lab 02: KQL join, let a parsování

*Spojíš stopy z několika tabulek, rozebereš text i JSON a zjistíš, co se dělo do půl hodiny po jednom kliknutí.*

## Cíl

Po labu umíš:

- pojmenovat části dotazu pomocí `let`,
- vybrat mezi `inner`, `innerunique` a `leftanti` a předem odhadnout počet řádků,
- složit události z více tabulek pomocí `union`,
- vytáhnout údaje z textu (`parse`) a z JSON (`parse_json`, `mv-expand`),
- najít poslední záznam (`arg_max`) a omezit spojení časovým oknem.

**Cíl zkoušky:** *Identify threats by using Kusto Query Language (KQL)*, doména **Perform threat hunting (20–25 %)**.

**Navazuje na:** lekci 03. **Čas:** asi 75 minut.

## Co potřebuješ

- přečtenou lekci 03 a hotový lab 01,
- soubor `ukoly.kql` z této složky, do kterého si píšeš dotazy a poznámky,
- jednu ze dvou cest níže.

Data popisují smyšlenou firmu Zelená kancelář s.r.o. Popis tabulek je v `labs/data/README.md`. Soubor `labs/data/SOLUTION-pribeh.md` zatím neotvírej, prozradil by ti i lab 03.

## Krok 1: Vyber si cestu

### Offline: pískoviště ve hře

1. Otevři v prohlížeči `Hra-SC-200.html`.
2. Přejdi na KQL pískoviště. Tabulky už jsou nahrané, nic nevkládáš.
3. Napiš dotaz a spusť ho tlačítkem **Spustit** nebo Ctrl+Enter (na Macu Cmd+Enter).

Pískoviště umí jen část KQL. Na tento lab stačí. Vždy spustí jen jeden dotaz.

### Online: Azure Data Explorer

1. Otevři https://dataexplorer.azure.com/freecluster a přihlas se účtem Microsoft. Předplatné Azure ani kartu nepotřebuješ. Můžeš použít i veřejný cluster help: https://dataexplorer.azure.com/clusters/help/databases/Samples
2. Otevři `labs/data/data.kql` a zkopíruj blok tabulky, kterou úkol používá. Začíná `let NázevTabulky = datatable(` a končí řádkem `];`.
3. Vlož blok do editoru a **hned pod něj** svůj dotaz. Mezi příkazy `let` nesmí být prázdný řádek.
4. Označ všechno, blok i dotaz, a spusť.

| Úkol | Které bloky vložit | Řádky v `data.kql` |
|---|---|---|
| 1, 2, 7 | `SigninLogs` | 102–259 |
| 3 | `CommonSecurityLog`, `SigninLogs`, `Syslog` | 757–825, 102–259, 703–756 |
| 4 | `Syslog` | 703–756 |
| 5, 6a | `OfficeActivity` | 512–579 |
| 6b | `AlertInfo` | 874–883 |
| 8 | `UrlClickEvents`, `DeviceProcessEvents` | 81–101, 260–346 |

## Krok 2: Dohodni se s časem

Data mají pevné datum **2. až 5. 11. 2026** v UTC. `ago()` by hledalo od dnešního dne a nic by nenašlo. Proto piš:

`| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))`

- `datetime(2026-11-05)` znamená půlnoc na **začátku** 5. 11. S takovým koncem bys o celý poslední den přišel.
- Tabulky Sentinelu mají čas ve sloupci `TimeGenerated`, tabulky Defenderu v `Timestamp`. V tomto labu mají `Timestamp` tabulky `UrlClickEvents`, `DeviceProcessEvents` a `AlertInfo`.

## Krok 3: Pracuj pořád stejně

1. Přečti úkol a **napiš si odhad**, kolik řádků vyjde.
2. Napiš dotaz po částech a po každé části ho spusť.
3. Porovnej výsledek s odhadem. Rozdíl je to nejcennější, co ti lab dá.
4. Zapiš jednou větou, co jsi zjistil.

Nápovědu otevři po pěti minutách bez pokroku, řešení až po vlastním pokusu.

## Úkoly

### Úkol 1: let

Z adresy `203.0.113.77` přišla v noci řada přihlášení. Ulož začátek období, konec období a adresu do tří `let`. Nad `SigninLogs` pak pro každý `ResultType` spočítej `Pokusy`, `Ucty` (počet různých účtů), `Prvni` a `Posledni` čas.

<details>
<summary>Nápověda</summary>

Různé účty spočítá `dcount(UserPrincipalName)`, krajní časy `min()` a `max()`. Co kódy znamenají, prozradí sloupec `ResultDescription`. Úspěch poznáš v těchto datech podle hodnoty `"0"`. Je to text, proto uvozovky.

</details>

### Úkol 2: join třikrát jinak

Které z napadených účtů se později úspěšně přihlásily z jiné podezřelé adresy, `198.51.100.23`?

- **Vlevo:** neúspěšná přihlášení z `203.0.113.77`, sloupce `NeuspechCas` a `UserPrincipalName`.
- **Vpravo:** úspěšná přihlášení z `198.51.100.23`, sloupce `UspechCas` a `UserPrincipalName`.

1. **2a:** Spoj je pomocí `kind=inner`.
2. **2b:** Smaž `kind=inner` a spusť dotaz znovu. Proč se počet změnil?
3. **2c:** Použij `kind=leftanti` a spočítej `Pokusy` podle účtu. Kdo v seznamu chybí?

<details>
<summary>Nápověda</summary>

Obě strany si pojmenuj přes `let` a přejmenuj v nich čas, ať se sloupce nepletou. Klíč je `on UserPrincipalName`. Druh `join` bez `kind` je `innerunique`: než začne spojovat, nechá vlevo od každého klíče jen jeden řádek. `leftanti` vrací jen levé sloupce, `UspechCas` v něm tedy není.

</details>

### Úkol 3: union

Kde všude se adresa `203.0.113.77` objevila? Projdi `CommonSecurityLog`, `SigninLogs` a `Syslog`. Každé větvi dej sloupce `TimeGenerated`, `Zdroj` a `Detail`. Nakonec podle `Zdroj` spočítej `Udalosti`, `Prvni` a `Posledni` a seřaď je podle prvního výskytu.

<details>
<summary>Nápověda</summary>

Ve firewallu je adresa ve sloupci `SourceIP`, v přihlášeních v `IPAddress`. `Syslog` ji má jen uvnitř textu, použij `SyslogMessage has "203.0.113.77"`. Sloupec se zdrojem vyrobíš v každé větvi sám: `Zdroj = "Firewall"`. Text složíš přes `strcat()`.

</details>

### Úkol 4: parse nad Syslog

Zprávy služby `sshd` vypadají třeba takto: `Failed password for root from 203.0.113.77 port 40000 ssh2`

1. **4a:** Pomocí `parse` vytáhni `Cil`, `Ip` a `Port` (jako `int`). Spočítej všechny řádky a řádky, které se nerozebraly.
2. **4b:** Použij `parse-where`. U některých zpráv je před jménem `invalid user `. Odděl ho a spočítej `Pokusy` podle účtu.

<details>
<summary>Nápověda</summary>

Vzor střídá pevný text a sloupce: `parse SyslogMessage with "Failed password for " Cil:string " from " Ip:string ...`. Hlídej mezery uvnitř uvozovek. Nerozebrané řádky spočítá `countif(isempty(Ip))`. Text odstraníš přes `replace_string(Cil, "invalid user ", "")`.

</details>

### Úkol 5: parse_json

V `OfficeActivity` najdi operaci `New-InboxRule`, tedy nové pravidlo ve schránce. Sloupec `Parameters` je text s polem JSON. Vytáhni hodnotu prvního parametru (`Pravidlo`), jméno druhého (`DruhyParametr`) a hodnotu třetího (`Slozka`). Které pravidlo je podezřelé?

<details>
<summary>Nápověda</summary>

Nejdřív `extend P = parse_json(Parameters)`. Pole se čísluje od nuly, první hodnota je `P[0].Value`. Na velikosti písmen záleží. Výsledek obal funkcí `tostring()`.

</details>

### Úkol 6: mv-expand

1. **6a:** V úkolu 5 jsi spoléhal na pořadí parametrů. Teď je rozbal na řádky a najdi `MoveToFolder` podle jména.
2. **6b:** V `AlertInfo` je 8 výstrah. Rozbal `AttackTechniques`, ať má každá technika vlastní řádek. Kolik řádků vyšlo a které výstrahy chybí?

<details>
<summary>Nápověda</summary>

Po `mv-expand P` je v každém řádku jeden parametr, takže stačí `P.Name` a `P.Value`. I `AttackTechniques` je text, nejdřív ho převeď přes `parse_json()`. K 6b: co udělá `mv-expand` s prázdným polem `[]`?

</details>

### Úkol 7: arg_max

1. **7a:** Najdi poslední záznam v `SigninLogs` pro `tomas.kral@zelenakancelar.example` a `lucie.horakova@zelenakancelar.example`. Ukaž čas, `IPAddress`, `Location` a `ResultType`.
2. **7b:** Totéž pro všechny účty, ale jen ze záznamů, kde `RiskLevelDuringSignIn == "high"`. Proč se výsledek liší?

<details>
<summary>Nápověda</summary>

`summarize arg_max(TimeGenerated, IPAddress, Location, ResultType) by UserPrincipalName`. Rozhoduje, jestli filtr stojí před `summarize`.

</details>

### Úkol 8: časové okno

V `UrlClickEvents` najdi kliknutí, kde `IsClickedThrough == true`. Které procesy se stejnému uživateli spustily do 30 minut po něm? Ukaž i dobu od kliknutí. Pak okno zkrať na 10 minut a porovnej.

<details>
<summary>Nápověda</summary>

Spoj `UrlClickEvents` a `DeviceProcessEvents` přes `AccountUpn` a oba časy si předtím přejmenuj. `join` páruje jen podle klíče, okno přidej až za něj: `| where ProcesCas between (KlikCas .. (KlikCas + 30m))`. Dobu dostaneš odečtením obou časů.

</details>

## Jak poznáš, že je hotovo

- [ ] Úkol 1: tři řádky, dohromady 44 pokusů.
- [ ] Úkol 2: `inner` 3 řádky, `innerunique` 2 řádky, `leftanti` 20 účtů.
- [ ] Úkol 3: tři zdroje, dohromady 64 událostí.
- [ ] Úkol 4: 16 řádků, z toho 4 nerozebrané. Potom 4 účty po 3 pokusech.
- [ ] Úkol 5: dvě pravidla a umíš říct, které je podezřelé.
- [ ] Úkol 6: 2 řádky s `MoveToFolder`, 5 řádků s technikami.
- [ ] Úkol 7: v 7a jsou obě přihlášení z `CZ`, v 7b oba záznamy ze `SG`.
- [ ] Úkol 8: 6 procesů v okně 30 minut, 3 v okně 10 minut.
- [ ] Bez papíru vysvětlíš rozdíl mezi `inner`, `innerunique` a `leftanti`.

Řešení s vysvětlením je v `solution/reseni.kql.md`.

## Když to nefunguje

| Co vidíš | Co zkontrolovat |
|---|---|
| Prázdný výsledek | Není v dotazu `ago()`? Nekončí období příliš brzy? |
| Tabulka se online nenašla | Vložil jsi její blok `let` a označil ho spolu s dotazem? |
| Chyba u `let` | Chybí středník, nebo je mezi příkazy prázdný řádek? |
| Prázdné sloupce po `parse` | Sedí ve vzoru každá mezera? |
| `join` vrací málo řádků | Chybí `kind=inner`? |
| Prázdná hodnota z JSON | Použil jsi `parse_json()`? Sedí velká písmena v `Name` a `Value`? |

## Co si odneseš

1. `join` bez `kind` není `inner`.
2. `parse` nechává i nerozebrané řádky, `parse-where` je zahodí.
3. `mv-expand` potichu odstraní řádky s prázdným polem.
4. Blízkost v čase je stopa, ne důkaz.
