# Lab 07: Sběr dat a DCR

*Navazuje na lekce 09 a 10. Rozhodneš, kudy data do Sentinelu potečou, opravíš rozbité pravidlo sběru a ověříš si na datech, co by špatné nastavení stálo.*

## Cíl

Po labu umíš:

- vybrat ke zdroji konektor a říct, do které tabulky data dorazí,
- přečíst DCR v JSON a najít v ní chyby, včetně těch v `xPathQueries`,
- rozebrat CEF řádek na sloupce tabulky `CommonSecurityLog`,
- naplánovat Windows Event Forwarding (WEF).

**Cíle zkoušky:**

- *Select data connectors based on data source requirements, including Windows logs and security events*
- *Configure collection of Windows Security events by using Windows Security Events via AMA, including data collection rules*
- *Plan and configure collection of Windows Security events by using Windows Event Forwarding (WEF)*
- *Plan and configure Syslog via AMA and Common Event Format (CEF) via AMA connectors*

Úkol 1 se okrajově dotkne i Azure Activity, indikátorů hrozeb a vlastních tabulek.

**Čas:** asi 110 minut. Klidně si ho rozděl, úkoly 1 až 5 na sobě nezávisí.

## Co potřebuješ

- přečtené lekce 09 a 10, z KQL `where`, `summarize`, `countif()` a `parse`
- textový editor
- jednu ze dvou cest níže pro dotazy

| Soubor | K čemu je |
|---|---|
| [konektory.md](konektory.md) | formulář k úkolu 1 |
| [dcr-chybna.json](dcr-chybna.json) | rozbitá DCR k úkolu 2 |
| [cef-rozbor.md](cef-rozbor.md) | CEF řádek a formulář k úkolu 3 |
| [wef-plan.md](wef-plan.md) | zadání a formulář k úkolu 5 |
| [ukoly.kql](ukoly.kql) | místo pro dotazy |

Formuláře si před vyplněním zkopíruj. Předplatné Azure nepotřebuješ, nic se nikam nenasazuje.

V úkolu 3 potkáš část útoku z příběhu v datech. Jestli chceš příběh nejdřív odhalit sám, udělej předtím lab 03.

## Krok 1: Připrav si dotazy

### Offline: pískoviště ve hře

1. Otevři v prohlížeči `Hra-SC-200.html`.
2. Přejdi na KQL pískoviště. Tabulky už jsou nahrané, nic nevkládáš.
3. Napiš dotaz a spusť ho. Pískoviště spustí vždy jen jeden.

### Online: Azure Data Explorer

1. Otevři https://dataexplorer.azure.com/freecluster (vlastní cluster zdarma) nebo cluster help: https://dataexplorer.azure.com/clusters/help/databases/Samples. Přihlas se účtem Microsoft.
2. V `labs/data/data.kql` zkopíruj blok potřebné tabulky, od `let NázevTabulky = datatable(` až po `];`.
3. Vlož ho do editoru a hned pod něj napiš dotaz. Prázdný řádek mezi nimi nenechávej.
4. Označ blok i dotaz a spusť je dohromady.

| Dotazy | Blok | Řádky v `data.kql` |
|---|---|---|
| 1, 2, 3, 10 | `SecurityEvent` | 611–702 |
| 4 | žádný | – |
| 5, 6 | `CommonSecurityLog` | 757–825 |
| 7, 8, 9 | `Syslog` | 703–756 |
| 11 | všechny tři | 611–825 |

### Čas

Data jsou z **2. až 5. 11. 2026**, `ago()` by online nic nenašlo. Piš:

`| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))`

## Úkol 1: Konektor k 10 zdrojům (20 minut)

Vyplň [konektory.md](konektory.md). U každého zdroje si polož tři otázky:

1. Kde zdroj běží? Windows, Linux, síťový prvek, Azure, cizí služba?
2. Smí na něm být agent?
3. V jakém formátu data jsou?

<details><summary>Nápověda 1: kde agent být nemůže</summary>

Windows bez agenta přeposílá události na jiný server přes WEF. Síťový prvek posílá zprávy na linuxový log forwarder. V obou případech agent běží až na tom prostředníkovi.

</details>

<details><summary>Nápověda 2: Azure</summary>

Vytvoření a smazání prostředku je *control plane*, tedy activity log. Čtení tajemství je *data plane*, tedy resource log, a ten se bez diagnostic setting nesbírá.

</details>

<details><summary>Nápověda 3: zdroj 10</summary>

Data umí aplikace poslat sama. Hledej v lekci 10 API, ne konektor. Pozor na starší HTTP Data Collector API, to už podporované není.

</details>

## Úkol 2: Oprav DCR (35 minut)

Kolega připravil [dcr-chybna.json](dcr-chybna.json) pro servery `ZK-SRV-DC01` a `ZK-SRV-FILE01`. Má sbírat:

- **přihlášení:** 4624, 4625, 4634, 4672
- **správu účtů, skupin a auditu:** 1102, 4719, 4720, 4722 až 4729, 4732, 4733, 4735, 4737 až 4740, 4754 až 4757
- **spuštění `powershell.exe`:** 4688
- **bloky kódu PowerShellu:** 4104

Všechno má dorazit do tabulky `SecurityEvent`. JSON je zapsaný správně, editor tedy nic nepodtrhne. Přesto je v něm **8 chyb**.

1. Přečti DCR odspodu: `dataFlows` → `destinations` → `dataSources`. Sedí na sebe jména?
2. Projdi pět řádků v `xPathQueries`. Některé mají víc chyb než jednu.
3. Ke každé chybě napiš, jak by se projevila: odmítnutí, nebo ticho?
4. Ulož opravenou verzi jako `moje-dcr.json`.
5. Napiš **dotazy 1, 2 a 3** z [ukoly.kql](ukoly.kql) a doplň: Kolik z 90 událostí by přišlo při sadě Minimal a kolik při Common? Co vrátí podmínka s `and`?

<details><summary>Nápověda 1: jména</summary>

`dataFlows` jen odkazuje. Stream musí být stejný jako ve zdroji dat a cíl se musí jmenovat stejně jako v `destinations`.

</details>

<details><summary>Nápověda 2: tvar XPath</summary>

Každý řádek má tvar `NázevLogu!XPath`. Zkontroluj, že log nechybí a že událost v tom logu opravdu vzniká. Kde bydlí 4104, najdeš v lekci 09 nebo v dokumentaci k WEF.

</details>

<details><summary>Nápověda 3: limit</summary>

Spočítej výrazy na třetím řádku. DCR dovolí 20 v jednom poli, `Get-WinEvent` 23. Co z toho plyne pro test na vlastním počítači?

</details>

<details><summary>Nápověda 4: and, or, contains</summary>

Může mít jedna událost dvě různá ID? A které funkce XPath 1.0 ve Windows neumí?

</details>

Máš-li počítač s Windows, vyzkoušej si XPath v PowerShellu. Část před vykřičníkem patří do `-LogName`, zbytek do `-FilterXPath`:

```powershell
$XPath = '*[System[EventID=1035]]'
Get-WinEvent -LogName 'Application' -FilterXPath $XPath
```

Hlášení „No events were found…“ znamená, že dotaz může být v pořádku, jen u tebe žádná taková událost není. „The specified query is invalid“ je chyba zápisu.

## Úkol 3: Rozeber CEF řádek (20 minut)

1. Vyplň tabulky v [cef-rozbor.md](cef-rozbor.md) ručně, bez KQL.
2. **Dotaz 4:** rozeber stejný řádek pomocí `parse`.
3. **Dotaz 5:** najdi v `CommonSecurityLog` skutečný záznam a porovnej hodnoty.
4. **Dotaz 6:** zjisti, kdo další s adresou `203.0.113.145` mluvil a kolik bajtů odeslal.
5. Odpověz na pět otázek na konci formuláře.

<details><summary>Nápověda 1: hlavička</summary>

Hlavička CEF má sedm polí oddělených svislítkem: verze formátu, výrobce, produkt, verze produktu, číslo typu události, název, závažnost. Za posledním svislítkem začíná rozšíření.

</details>

<details><summary>Nápověda 2: parse</summary>

Střídej pevný text a sloupec s typem: `" src=" SourceIP:string " spt=" SourcePort:int " dst="`. Mezera před klíčem je důležitá, odděluje předchozí hodnotu.

</details>

<details><summary>Nápověda 3: out a in</summary>

Dívej se očima zdroje spojení: co odešlo ven a co přišlo dovnitř. Velikosti v CSV ti prozradí, který sloupec je který.

</details>

## Úkol 4: Syslog: úroveň a duplicity (10 minut)

Pro facility `auth` chceš v DCR nastavit minimální úroveň `LOG_ERR`, ať je dat míň.

1. **Dotaz 7:** spočítej zprávy podle `Facility` a `SeverityLevel`.
2. **Dotaz 8:** kolik zpráv z `auth` by zůstalo a kolik by zmizelo? Podívej se, **které** to jsou.
3. **Dotaz 9:** ověř, že se do `Syslog` nedostaly zprávy CEF.
4. Rozhodni, jestli bys `LOG_ERR` nastavil.

<details><summary>Nápověda</summary>

Minimální úroveň bere ji samotnou a všechno závažnější: `LOG_ERR`, `LOG_CRIT`, `LOG_ALERT`, `LOG_EMERG`. V datech je úroveň zapsaná jako `err`. K dotazu 9 se inspiruj transformací z lekce 10, jen podmínku otoč.

</details>

## Úkol 5: Naplánuj WEF (20 minut)

1. Vyplň [wef-plan.md](wef-plan.md).
2. **Dotaz 10:** kolik strojů dnes logy do `SecurityEvent` posílá a kolik stanic je v nich jen zmíněných? Ten rozdíl je důvod, proč WEF plánuješ.

<details><summary>Nápověda 1: kdo začíná spojení</summary>

Nový notebook se má přihlásit sám. Seznam strojů na kolektoru by to nesplnil.

</details>

<details><summary>Nápověda 2: výpočty</summary>

- výdrž v hodinách = velikost logu ÷ přírůstek za hodinu
- stabilní WEC na běžném hardwaru zvládne průměrně 3 000 událostí/s
- záložní WEC dostává **stejné** události jako hlavní, zátěž tedy nedělí

</details>

<details><summary>Nápověda 3: XML</summary>

V XML je název logu v atributu `Path`. Vykřičník sem nepatří, ten je jen v DCR. Vymazání Security logu má ID 1102.

</details>

## Úkol 6: Zmlkl některý zdroj? (5 minut)

**Dotaz 11:** pro každou ze tří tabulek zjisti počet řádků a poslední událost. Která zmlkla první? Stačí to jako důkaz výpadku?

<details><summary>Nápověda</summary>

Každou tabulku zvlášť zmenši na jeden řádek přes `summarize`, přidej sloupec `Tabulka` a spoj je pomocí `union`.

</details>

## Hotovo, když

- ☐ máš 10 vyplněných zdrojů a víš, který konektor zbyl
- ☐ našel jsi všech 8 chyb a opravená DCR má v `xPathQueries` jen řádky s názvem logu a s nejvýš 20 výrazy
- ☐ dotaz 2 vrátí 90, **0** a 59
- ☐ dotaz 4 vrátí jeden řádek s 15 sloupci a hodnoty sedí s dotazem 5
- ☐ dotaz 6 vrátí 2 zdrojové adresy
- ☐ víš, které 4 zprávy by úroveň `LOG_ERR` zahodila
- ☐ plán WEF nemá prázdné pole a výpočty vyšly 80 událostí/s, 64 hodin a 336 MB
- ☐ bez papíru řekneš, kdy skončí událost ve `SecurityEvent` a kdy ve `WindowsEvent`

Řešení: [konektory](solution/konektory.md), [chyby v DCR](solution/dcr-chyby.md), [opravená DCR](solution/dcr-opravena.json), [rozbor CEF](solution/cef-rozbor.md), [plán WEF](solution/wef-plan.md), [dotazy](solution/reseni.kql.md).

## Máš-li Sentinel (nepovinné)

1. V **Content hub** nainstaluj řešení **Windows Security Events** a otevři stránku konektoru **Windows Security Events via AMA**.
2. Zvol **+Add data collection rule** a na kartě **Collect** vyber **Custom**.
3. Vlož opravené XPath dotazy jeden po druhém přes **Add**. Tady jsou zpětná lomítka jednoduchá, zdvojují se jen v JSON.
4. Bez testovacího stroje skonči u **Review + create** a pravidlo nevytvářej.

## Co si odneseš

1. Stejný Security log má podle cesty jinou tabulku: AMA plní `SecurityEvent`, WEF `WindowsEvent`.
2. Nejhorší chyba v DCR je ta, která projde a jen mlčky nic nesbírá.
3. Než něco odfiltruješ, podívej se, co přesně zmizí.
