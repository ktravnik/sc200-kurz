# Lab 10: Zásah na zařízení

*Navazuje na lekci 16. Z dat zjistíš, co se na dvou zařízeních stalo, vybereš zásah a připravíš si live response krok za krokem.*

> **Cíl:** U sedmi situací vybereš a seřadíš akce, každou obhájíš důkazem a napíšeš plán live response jen s příkazy, které dokumentace zná.
>
> **Lekce:** 16. Hodí se i KQL z lekcí 03 a 04.
>
> **Čas:** asi 100 minut: dotazy 45, karty 30, plán 25.

Pokryté cíle zkoušky (doména *Respond to security incidents*, 35–40 %):

- *Investigate device timelines* (jen princip: osu si složíš v KQL)
- *Perform actions on the device, including live response and collecting investigation packages*
- *Perform evidence and entity investigation*
- *Investigate and remediate incidents identified by automatic attack disruption* (karta G)

## Situace

Pracuješ v SOC firmy Zelená kancelář s.r.o. Lucie Horáková otevřela 3. listopadu 2026 fakturu, která fakturou nebyla. Ty máš zjistit, co se dělo na jejím notebooku `zk-nb-07`, jestli útok pokračoval jinam a co s tím udělat.

Firma, lidé i adresy jsou vymyšlené. Místo škodlivých příkazů je v datech jen zástupný text.

```mermaid
flowchart LR
    A["Důkazy v KQL<br/>úkoly 1 až 7"] --> B["Karty situací<br/>úkol 8"]
    B --> C["Plán live response<br/>úkol 9"]
    C --> D["Porovnání<br/>se složkou solution"]
```

## Co potřebuješ

- přečtenou lekci 16, hlavně části 4, 5 a 7
- [dotazy.md](dotazy.md): rozpracované dotazy s mezerami `____`
- [karty-situaci.md](karty-situaci.md): sedm karet k vyplnění
- [plan-live-response.md](plan-live-response.md): šablona plánu a seznam povolených příkazů
- pískoviště KQL (offline), nebo prohlížeč a účet Microsoft (online)

Předplatné ani přístup k Defender portálu nepotřebuješ. Do `labs/data/SOLUTION-pribeh.md` a do složky `solution/` se zatím nedívej.

## Krok za krokem

### 1. Připrav si prostředí

**Offline cesta (doporučená):**

1. Otevři `Hra-SC-200.html` v prohlížeči a přejdi do pískoviště KQL. Tabulky jsou v něm už nahrané.
2. Spusť zkušební dotaz níže.

**Online cesta:**

1. Otevři https://dataexplorer.azure.com/freecluster a přihlas se účtem Microsoft. Druhá možnost je veřejný cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples
2. V `labs/data/data.kql` najdi blok své tabulky. Začíná třeba `let DeviceProcessEvents = datatable(` a končí řádkem `];`.
3. Zkopíruj celý blok do editoru a hned pod něj vlož dotaz, **bez prázdného řádku** mezi nimi. Používá-li dotaz víc tabulek (úkol 7), vlož pod sebe blok každé z nich.
4. Označ všechno dohromady a spusť přes **Run** nebo *Shift* + *Enter*.

Zkušební dotaz:

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Očekávaný výsledek: jeden řádek s hodnotou 85.

**Pozor na čas.** Data jsou z 2. až 5. listopadu 2026 a časy jsou v UTC. Piš proto `between (datetime(...) .. datetime(...))`, ne `ago()`.

### 2. Najdi důkazy

Projdi úkoly 1 až 7 v `dotazy.md`. Nejdřív odhadni výsledek, potom dotaz spusť a nález si zapiš.

### 3. Rozhodni

Vyplň karty. Akci bez důkazu si označ otazníkem: je to domněnka.

### 4. Naplánuj live response

Vyplň šablonu plánu. Každý příkaz si zkontroluj v tabulce povolených příkazů.

### 5. Porovnej

Teprve teď otevři `solution/`. Kde se lišíš, napiš si jednou větou proč.

## Úkoly

### Úkol 1: Která zařízení mají alert? (AlertEvidence)

Vypiš zařízení, jejich alerty a vážnost. Zapamatuj si, které zařízení v seznamu **není**. Vrátíš se k tomu v úkolu 5.

<details><summary>Nápověda</summary>

Některé důkazy zařízení nemají, třeba uživatel nebo adresa. Prázdné hodnoty vyřadí `isnotempty(DeviceName)`.
</details>

### Úkol 2: Jak se útok dostal dovnitř? (DeviceFileEvents)

Najdi soubor, který se 3. 11. objevil na `zk-nb-07`. Zapiš si celou cestu a SHA1. Potom ověř, zda ho má ještě někdo jiný.

<details><summary>Nápověda</summary>

Cesta je ve `FolderPath`. Pro druhý dotaz vynech filtr na zařízení a filtruj podle `SHA1`. Zařízení spočítá `dcount(DeviceName)`.
</details>

### Úkol 3: Co se potom spustilo? (DeviceProcessEvents)

Sestav řetěz rodič a potomek. Jeden řádek k útoku nepatří. Který a proč?

<details><summary>Nápověda</summary>

`InitiatingProcessFileName` je rodič, `FileName` je nový proces. U podezřelého řádku si přečti i celý příkaz rodiče (`InitiatingProcessCommandLine`): se kterým dokumentem pracoval?
</details>

### Úkol 4: Je kódovaný PowerShell vždy útok? (DeviceProcessEvents)

Najdi všechna spuštění s `EncodedCommand` v celé firmě a seskup je podle rodiče a účtu.

<details><summary>Nápověda</summary>

Seskupuj podle `InitiatingProcessFileName`. Seznam zařízení v jedné buňce udělá `make_set(DeviceName)`.
</details>

### Úkol 5: Kolik stálo čekání? (DeviceNetworkEvents)

Druhý alert přišel 3. 11. v 09:10. Co notebook stihl po 09:15? A která další zařízení mluvila se stejnou adresou?

<details><summary>Nápověda</summary>

Adresu řídicího serveru máš v `AlertEvidence` ve sloupci `RemoteIP`. Vzdálená plocha používá port 3389. Ve druhém dotazu vynech filtr na zařízení.
</details>

### Úkol 6: Co se dělo na serveru? (DeviceFileEvents, DeviceProcessEvents)

Vypiš soubory vytvořené 4. 11. na `zk-srv-file01`. Porovnej velikost archivu se součtem dokumentů. Který proces a účet archiv vytvořil?

<details><summary>Nápověda</summary>

Archiv poznáš podle přípony `.7z`. Kdyby v něm byly jen dokumenty, které vidíš, jak velký by nejspíš byl?
</details>

### Úkol 7: Jedna osa pro obě zařízení

Spoj procesy, soubory a síť do jedné časové osy. Kolik minut uběhlo od vzniku archivu k prvnímu spojení serveru ven?

<details><summary>Nápověda 1</summary>

Tabulky spojí pod sebe `union`. Všechny tři části musí vrátit stejné sloupce, proto se na konci každé dělá `project`.
</details>

<details><summary>Nápověda 2: mám v ose moc šumu</summary>

U procesů vezmi z notebooku jen řádky, kde je rodičem `powershell.exe`, nebo kde se v příkazu či v příkazu rodiče vyskytuje `faktura-2026-1187`. Ze serveru vezmi všechno.
</details>

### Úkol 8: Karty situací

Vyplň [karty-situaci.md](karty-situaci.md). Karty A až D stojí na datech, E až G jsou vymyšlené.

<details><summary>Nápověda 1: jak začít</summary>

Polož si čtyři otázky: Je zařízení onboardované? Hrozí teď šíření nebo únik? Co bych nápravou ztratil? Koho zásah zastaví v práci?
</details>

<details><summary>Nápověda 2: izolace, nebo omezení aplikací?</summary>

**Isolate device** bere síť. **Restrict app execution** síť nechá a omezí, co se smí spustit. Podle toho, co ti hrozí, vyber.
</details>

<details><summary>Nápověda 3: karta F</summary>

Kdo může blokovat zařízení, na kterém žádný Defender neběží? Jedině jeho okolí.
</details>

### Úkol 9: Plán live response

Vyplň [plan-live-response.md](plan-live-response.md) pro notebook i server. Vyznač hranici, za kterou už zařízení měníš.

<details><summary>Nápověda 1</summary>

Nejdřív příkazy, které jen čtou, potom `getfile`, a teprve nakonec `remediate`.
</details>

<details><summary>Nápověda 2: běžící PowerShell</summary>

Najdi v lekci 16, co přesně `remediate` udělá s procesem. Potom se podívej, kde `powershell.exe` leží.
</details>

## Jak poznáš, že je hotovo

- ☐ Víš, že alert mají 2 zařízení a že souborový server mezi nimi není.
- ☐ Máš cestu a SHA1 faktury a víš, že je jen na 1 zařízení.
- ☐ Ze 7 řádků v úkolu 3 umíš vyřadit ten, který k útoku nepatří.
- ☐ Umíš vysvětlit, proč 4 notebooky s kódovaným PowerShellem neizoluješ.
- ☐ Víš, že po 09:15 proběhlo ještě 8 spojení na řídicí server a 1 vzdálená plocha na souborový server.
- ☐ Společná osa má 27 řádků a okno na serveru trvalo 8 minut a 25 sekund.
- ☐ Všech 7 karet má pořadí akcí a u karet A až D je i důkaz z dat.
- ☐ V plánu není `collect`, `scan`, `isolate`, `release` ani žádný obyčejný příkaz Windows.
- ☐ `getfile` je v plánu před `remediate`.

Řešení: [dotazy](solution/reseni.kql.md), [karty](solution/karty-situaci.md), [plán live response](solution/plan-live-response.md).

## Jak by to bylo v ostrém portálu

- Osu zařízení najdeš v **Assets > Devices** > zařízení > **Timeline**. KQL se hodí, když potřebuješ víc zařízení najednou.
- Akce jsou nahoře na stránce zařízení, jejich výsledek v **Action center**. Úplná sada vyžaduje **Defender for Endpoint Plan 2**.
- Skutečné akce zkoušej jen na vlastním testovacím zařízení, nikdy ne na cizím.

## Časté chyby

1. **Řídíš se jen alerty.** Server žádný nemá, a přesto z něj odešla data.
2. **Mažeš dřív, než sbíráš.** Po `remediate` na faktuře už vzorek přes `getfile` nestáhneš.
3. **Pleteš si Isolate a Contain.** Isolate je pro onboardované zařízení, Contain pro nespravované.
4. **Píšeš `collect` na Windows.** Tam slouží tlačítko **Collect investigation package**.
5. **Věříš PID z logu.** Číslo procesu platilo v okamžiku záznamu. V relaci ho zjisti znovu.
6. **Uvolníš zařízení na zavolání.** Nejdřív náprava a kontrola, potom **Release from isolation**.
