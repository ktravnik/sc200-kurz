# Lab 11: Stopy v Microsoft 365

*Navazuje na [lekci 20](../../lekce-20.md). Dva účty, jedna cizí adresa a tři tabulky, z nichž každá vidí jen kus příběhu.*

> **Cíl:** Najdeš škodlivé pravidlo ve schránce, hromadné stahování a výčet uživatelů přes Microsoft Graph. Spojíš je do časové osy a u každé otázky poznáš, jestli patří do Auditu, Content search, nebo Graph logů.

**Pokryté cíle zkoušky**, doména *Respond to security incidents* (35–40 %):

- *Investigate threats by using Microsoft Purview Audit*
- *Investigate threats by using Content search in Microsoft Purview eDiscovery*
- *Investigate threats by using Microsoft Graph activity logs*

**Čas:** asi 80 minut. Máš-li jen půl hodiny, udělej úkoly 2, 4 a 6.

## O co jde

Firma Zelená kancelář změnila hesla dvěma lidem, Tomášovi a Lucii. Vedoucí chce vědět, co útočník v Microsoft 365 stihl. Máš tři tabulky:

| Tabulka | Co v ní je | Sloupec s časem | Kdo | Odkud |
|---|---|---|---|---|
| `OfficeActivity` | auditní záznamy Exchange a SharePointu v Sentinelu | `TimeGenerated` | `UserId` (e-mail) | `ClientIP` |
| `CloudAppEvents` | aktivity v cloudových aplikacích v Defender XDR | `Timestamp` | `AccountObjectId`, `AccountDisplayName` | `IPAddress` |
| `MicrosoftGraphActivityLogs` | HTTP požadavky na Microsoft Graph | `TimeGenerated` | `UserId` (ID účtu, ne e-mail) | `IPAddress` |

Totéž se tu jmenuje pokaždé jinak. Než napíšeš `where`, podívej se do téhle tabulky.

## Co potřebuješ

- přečtenou lekci 20, z KQL `where`, `summarize`, `mv-expand`, `join` a `union`
- [ukoly.kql](ukoly.kql): zadání a kostry dotazů
- [casova-osa.md](casova-osa.md): prázdná časová osa
- [karty-zdroju.md](karty-zdroju.md): devět situací k rozhodnutí
- jednu ze dvou cest níže

Licenci ani tenant nepotřebuješ. Soubor `SOLUTION-pribeh.md` ve složce `labs/data` nech zavřený, dokud nebudeš hotový.

### Offline cesta

1. Otevři `Hra-SC-200.html` a v ní pískoviště KQL. Tabulky už jsou nahrané.
2. Vlož jeden dotaz a spusť ho.

### Online cesta

1. Otevři https://dataexplorer.azure.com/freecluster (vlastní cluster zdarma), nebo cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples. Přihlas se účtem Microsoft.
2. V `labs/data/data.kql` zkopíruj celý blok `let` každé tabulky, kterou úkol používá:

   | Tabulka | Řádky v `data.kql` | Úkoly |
   |---|---|---|
   | `OfficeActivity` | 512–579 | 1, 2, 3, 4, 5, 8 |
   | `CloudAppEvents` | 580–610 | 2, 5, 7, 8 |
   | `MicrosoftGraphActivityLogs` | 826–859 | 6, 7, 8 |
   | `EmailEvents` | 3–80 | 3, 9 |
   | `SigninLogs` | 102–259 | 8 |

3. Hned pod `];` napiš dotaz, bez prázdného řádku mezi nimi. Když úkol potřebuje víc tabulek, vlož bloky pod sebe.
4. Označ bloky i dotaz a spusť.

### Pozor na čas

Data jsou z 2.–5. 11. 2026. Místo `ago()` proto piš pevné období. Vyzkoušej si to:

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Má vyjít **66**. Stejně zkontroluj `CloudAppEvents` (**29**, sloupec `Timestamp`) a `MicrosoftGraphActivityLogs` (**32**). Všechny časy jsou v UTC.

## Úkoly

### Úkol 1: Co se v logu běžně děje (5 minut)

Spočítej v `OfficeActivity` záznamy a různé uživatele podle `OfficeWorkload` a `Operation`. Která operace je nejvzácnější? A která má podezřele málo uživatelů na tolik záznamů?

<details><summary>Nápověda</summary>

`summarize Pocet = count(), Uzivatelu = dcount(UserId) by OfficeWorkload, Operation`

</details>

### Úkol 2: Pravidlo ve schránce (15 minut)

1. Najdi v `OfficeActivity` operace, které vytvářejí nebo mění pravidla schránky.
2. Sloupec `Parameters` je text s JSON polem. Rozbal ho, ať má každé nastavení pravidla vlastní řádek.
3. Najdeš dvě pravidla. Čím se liší? Napiš aspoň tři rozdíly.
4. Najdi stejnou operaci v `CloudAppEvents`. Co tam je navíc a co chybí?

<details><summary>Nápověda 1: operace</summary>

`New-InboxRule` a `Set-InboxRule` vznikají v Outlooku na webu, `UpdateInboxRules` v klientovi Outlook. Hledej všechny tři: `Operation in ("...", "...", "...")`.

</details>

<details><summary>Nápověda 2: rozbalení</summary>

Nejdřív `extend Parametr = parse_json(Parameters)`, potom `mv-expand Parametr`. Název nastavení je `tostring(Parametr.Name)`, hodnota `tostring(Parametr.Value)`.

</details>

<details><summary>Nápověda 3: CloudAppEvents</summary>

Operace je ve sloupci `ActionType`. E-mail uživatele získáš z `tostring(RawEventData.UserId)`.

</details>

### Úkol 3: Co pravidlo schovalo a co útočník viděl (10 minut)

Vedoucí se ptá: „Schovalo to pravidlo nějakou poštu? A četl ji útočník?“

1. Vypiš z `EmailEvents` poštu, která Tomášovi přišla **po** vzniku pravidla. Má některý předmět slovo z pravidla?
2. Spočítej záznamy `MailItemsAccessed`: všechny, z Tomášovy schránky a z adresy útočníka.
3. Napiš vedoucímu dvě věty: co víš a co z logů **neplyne**.

<details><summary>Nápověda</summary>

- Pravidlo se jmenuje `SubjectOrBodyContainsWords`. Kterou z těch dvou částí `EmailEvents` ukazuje?
- Tři počty najednou: `count()` a dvakrát `countif(...)`.
- Prázdný výsledek znamená „v tomhle logu to není“, ne „nestalo se to“.

</details>

### Úkol 4: Hromadné stahování (15 minut)

1. Kolik různých souborů stáhl každý uživatel za celé období?
2. Najdi, kdo stáhl za jednu hodinu aspoň 20 souborů. Přidej adresu, klienta, první a poslední čas a trvání.
3. Změň hodinové okno na desetiminutové. Proč dotaz najednou nic nenajde?

<details><summary>Nápověda 1</summary>

Operace je `FileDownloaded`. Různé soubory počítá `dcount(OfficeObjectId)`, protože dva weby mohou mít soubor stejného jména.

</details>

<details><summary>Nápověda 2: okno</summary>

Do `by` přidej `bin(TimeGenerated, 1h)`. U třetího bodu smaž řádek s prahem a podívej se, jak se soubory rozdělily. `bin()` krájí čas na pevné dílky od celé hodiny, ne od prvního stažení.

</details>

### Úkol 5: Dvě tabulky, dva počty (5 minut)

Kolik ze souborů stažených z adresy útočníka najdeš i v `CloudAppEvents`? Kterou tabulku použiješ, až budeš psát seznam uniklých dokumentů?

<details><summary>Nápověda</summary>

Ulož si názvy z `CloudAppEvents` (`ObjectName`) do `let` přes `distinct`. V `OfficeActivity` pak přidej `extend IVCloudApp = SourceFileName in (...)` a spočítej obě skupiny.

</details>

### Úkol 6: Výčet uživatelů přes Graph (15 minut)

1. Rozděl požadavky podle cesty bez parametrů. Které cesty volá víc lidí a které jen jeden?
2. Najdi, kdo vypisoval uživatele, skupiny a role. Přidej počet požadavků, časy, objem odpovědí, návratové kódy, klienta a oprávnění.
3. Dokumentace nabízí dotaz, který hledá kódy 401 a 403. Našel by tenhle výčet?

<details><summary>Nápověda 1: cesta</summary>

Všechno před otazníkem: `tostring(split(RequestUri, "?")[0])`. Funkci `parse_url()` pískoviště neumí, v portálu ji použít můžeš.

</details>

<details><summary>Nápověda 2: filtr</summary>

`RequestUri has_any ("users", "groups", "directoryRoles")`. Oprávnění z tokenu jsou ve sloupci `Scopes`.

</details>

<details><summary>Nápověda 3: kódy</summary>

401 a 403 znamenají neúspěšnou autorizaci. Spočítej přes `countif`, kolik jich v datech je.

</details>

### Úkol 7: Kdo je 3e6db3ea…? (5 minut)

`UserId` v Graph logu je ID účtu. Zjisti, čí je. Potom vypiš všechna Graph volání tohoto účtu a najdi rozdíl mezi člověkem a skriptem.

<details><summary>Nápověda</summary>

Dvojici ID a jméno má `CloudAppEvents`. Udělej z ní `distinct AccountObjectId, AccountDisplayName` a připoj ji přes `join kind=leftouter`. Druhý dotaz seskup podle `AppId, IPAddress, UserAgent, Scopes`.

</details>

### Úkol 8: Časová osa (10 minut)

Spoj `SigninLogs`, `OfficeActivity`, `CloudAppEvents` a `MicrosoftGraphActivityLogs` podle adresy útočníka. Výsledek ať má pro každý zdroj, účet a čin jeden řádek s prvním a posledním časem a počtem. Pak vyplň [casova-osa.md](casova-osa.md).

<details><summary>Nápověda</summary>

Každou tabulku nejdřív převeď přes `project` na stejné čtyři sloupce: `Cas`, `Zdroj`, `Ucet`, `Cin`. Teprve potom je spoj přes `union` a použij `summarize`.

</details>

### Úkol 9: Audit, Content search, nebo Graph? (10 minut)

Vyplň [karty-zdroju.md](karty-zdroju.md). Rozhodovací pravidlo:

| Ptáš se… | Zdroj | Jazyk |
|---|---|---|
| Kdo, kdy a odkud co **udělal**? | Purview Audit (v Sentinelu `OfficeActivity`) | formulář, PowerShell; v Sentinelu KQL |
| Kde leží zpráva nebo soubor a **co v nich je**? | Content search v Purview eDiscovery | Condition builder nebo KeyQL |
| Co po Microsoft Graph chtěl **program**? | Graph activity logs | KQL |

U karty B si ověř počet příjemců dotazem nad `EmailEvents`.

## Máš-li testovací tenant (nepovinné)

1. **Audit:** https://purview.microsoft.com → **Audit** → **Search**. Nastav jeden den v UTC, sebe jako uživatele a do **Activities - operations names** napiš `FileDownloaded`. Potřebuješ roli **View-Only Audit Logs** nebo **Audit Logs**. Čerstvá událost se obvykle objeví až za 60 až 90 minut.
2. **Content search:** **eDiscovery → Cases** → case → **Create a search**. Jako data source přidej jen vlastní schránku, napiš krátký dotaz v KeyQL a porovnej **Statistics** a **Sample**. Dotaz nenechávej prázdný, vrátil by veškerý obsah.
3. **Graph logy:** podívej se, zda jsou v diagnostic settings zapnuté a kam tečou.

Ve firemním tenantu nehledej bez pověření. Hledání v portálu se samo zapisuje do auditu.

## Hotovo, když

- ☐ umíš ze tří rozdílů obhájit, proč je jedno pravidlo škodlivé a druhé ne
- ☐ máš 24 stažených souborů, čas prvního a posledního a víš, proč desetiminutové okno selhalo
- ☐ víš, proč `CloudAppEvents` nestačí na seznam uniklých souborů
- ☐ našel jsi 10 volání Graphu a jméno jejich účtu
- ☐ časová osa má aspoň pět řádků a u každého je napsané, co z něj neplyne
- ☐ u všech devíti karet máš zdroj i důvod

Pak porovnej s řešením: [dotazy](solution/reseni.kql.md), [časová osa](solution/casova-osa.md), [karty](solution/karty-zdroju.md).

## Když to nejde

| Co vidíš | Co zkontrolovat |
|---|---|
| Neznámý sloupec `TimeGenerated` nebo `Timestamp` | `CloudAppEvents` a `EmailEvents` mají `Timestamp`, ostatní tři tabulky `TimeGenerated`. |
| `mv-expand` hlásí typ `string` | Chybí `parse_json(Parameters)`. |
| Prázdný výsledek | Rok 2026 a měsíc 11 v `datetime(...)`, velká písmena v názvu operace, příliš vysoký práh. |
| Pískoviště nezná `parse_url` | Použij `split(RequestUri, "?")[0]`. |
| Online chyba hned na začátku | Prázdný řádek mezi `];` a dotazem, nebo chybí blok `let`. |

## Zdroje

- [Search the audit log](https://learn.microsoft.com/en-us/purview/audit-search)
- [Audit log activities](https://learn.microsoft.com/en-us/purview/audit-log-activities)
- [Use MailItemsAccessed to investigate compromised accounts](https://learn.microsoft.com/en-us/purview/audit-log-investigate-accounts)
- [Learn about eDiscovery](https://learn.microsoft.com/en-us/purview/edisc)
- [Create a search for a case in eDiscovery](https://learn.microsoft.com/en-us/purview/edisc-search-query)
- [Access Microsoft Graph activity logs](https://learn.microsoft.com/en-us/graph/microsoft-graph-activity-logs-overview)
- [OfficeActivity](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/officeactivity), [CloudAppEvents](https://learn.microsoft.com/en-us/defender-xdr/advanced-hunting-cloudappevents-table), [MicrosoftGraphActivityLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/microsoftgraphactivitylogs)
