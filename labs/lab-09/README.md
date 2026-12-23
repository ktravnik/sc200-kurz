# Lab 09: Triage incidentu

*Navazuje na lekci 15. Převezmeš frontu pěti incidentů, najdeš v ní jeden velký útok a dovedeš ho až k závěrečné zprávě.*

> **Cíl:** Určíš pořadí, u každého incidentu obhájíš klasifikaci důkazem, rozepíšeš úkoly do případu a napíšeš zprávu, které rozumí i vedení.
>
> **Lekce:** 15. Hodí se i KQL z lekcí 02 a 03.
>
> **Čas:** asi 100 minut: dotazy 50, triage 15, případ 15, zpráva 20.

Pokryté cíle zkoušky (doména *Respond to security incidents*, 35–40 %):

- *Investigate and remediate alerts and incidents identified by Microsoft Sentinel* (triage, klasifikace, úkoly)
- *Investigate complex attacks, such as multi-stage, multi-domain, and lateral movement*
- *Manage security incidents by using case management*

## Situace

Je 5. listopadu 2026, 14:00 UTC. Přebíráš směnu v SOC firmy Zelená kancelář s.r.o. Ve frontě leží pět incidentů s osmi alerty. U některých nechali komentář kolegové. Ne všechno, co napsali, je pravda.

Firma, lidé i adresy jsou vymyšlené. Místo škodlivých příkazů je v datech jen zástupný text.

```mermaid
flowchart LR
    A["Fronta<br/>incident.json"] --> B["Důkazy v KQL<br/>úkoly 1 až 5"]
    B --> C["Pořadí a klasifikace<br/>úkol 6"]
    C --> D["Případ a úkoly<br/>úkol 7"]
    D --> E["Závěrečná zpráva<br/>úkol 8"]
```

## Co potřebuješ

- přečtenou lekci 15, hlavně části 4 až 6
- [incident.json](incident.json): fronta incidentů, otevřeš ji v libovolném textovém editoru
- [dotazy.md](dotazy.md): rozpracované dotazy s mezerami `____`
- [triage.md](triage.md), [pripad.md](pripad.md) a [zaverecna-zprava.md](zaverecna-zprava.md): formuláře k vyplnění
- pískoviště KQL (offline), nebo prohlížeč a účet Microsoft (online)

Formuláře si před vyplněním zkopíruj, třeba jako `moje-triage.md`. Přístup k Defender portal nepotřebuješ. Do `labs/data/SOLUTION-pribeh.md` a do složky `solution/` se zatím nedívej.

## Krok za krokem

### 1. Připrav si prostředí

**Offline cesta (doporučená):**

1. Otevři `Hra-SC-200.html` v prohlížeči a přejdi do pískoviště KQL. Tabulky jsou v něm už nahrané.
2. Spusť zkušební dotaz níže.

**Online cesta:**

1. Otevři https://dataexplorer.azure.com/freecluster a přihlas se účtem Microsoft. Druhá možnost je veřejný cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples
2. V `labs/data/data.kql` najdi blok své tabulky. Začíná třeba `let AlertInfo = datatable(` a končí řádkem `];`.
3. Zkopíruj celý blok do editoru a hned pod něj vlož dotaz, **bez prázdného řádku** mezi nimi. Používá-li dotaz víc tabulek (úkoly 1a, 3b a 4a), vlož pod sebe blok každé z nich.
4. Označ všechno dohromady a spusť přes **Run** nebo *Shift* + *Enter*.

Zkušební dotaz:

```kql
AlertEvidence
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Očekávaný výsledek: jeden řádek s hodnotou 16.

**Pozor na čas.** Data jsou z 2. až 5. listopadu 2026 a časy jsou v UTC. Piš proto `between (datetime(...) .. datetime(...))`, ne `ago()`.

### 2. Přečti frontu

Otevři `incident.json`. U každého incidentu si všimni závažnosti, stavu, pole `prirazeno`, entit a komentářů. Na konci souboru je krátký kontext firmy. Do `triage.md` si napiš první odhad pořadí. Budeš ho porovnávat s výsledkem.

### 3. Najdi důkazy

Projdi úkoly 1 až 5 v `dotazy.md`. Dotaz nejdřív doplň, potom odhadni výsledek a teprve pak ho spusť.

### 4. Rozhodni, naplánuj, napiš

Vyplň formuláře v pořadí `triage.md`, `pripad.md`, `zaverecna-zprava.md`.

### 5. Porovnej

Teprve teď otevři `solution/`. Kde se lišíš, napiš si jednou větou proč.

## Úkoly

### Úkol 1: Co ve frontě je (AlertInfo, AlertEvidence)

**1a.** Vypiš alerty od nejzávažnějšího a ke každému počet důkazů. Ověř, že sedí s `incident.json`.

**1b.** Najdi účty, adresy a zařízení, které jsou ve více než jednom alertu. Která entita spojuje dva různé incidenty?

<details><summary>Nápověda 1: propojení tabulek</summary>

Obě tabulky mají `AlertId`. Závažnost je text, abecedně ji neseřadíš správně. Proto si dotaz pomocí `case` vyrobí číslo.
</details>

<details><summary>Nápověda 2: entity</summary>

Entity jsou ve sloupcích `AccountUpn`, `RemoteIP` a `DeviceName`. `pack_array` je dá do jednoho pole a `mv-expand` z pole udělá řádky.
</details>

### Úkol 2: Patří incidenty k sobě? (SigninLogs)

**2a.** Noční směna píše, že při password spray se nikdo nepřihlásil. Ověř to.

**2b.** Vypiš přihlášení z adresy, kterou jsi našel v úkolu 1b.

<details><summary>Nápověda</summary>

Úspěšné přihlášení má `ResultType` rovno textu `"0"`. Je to text, ne číslo, proto uvozovky.
</details>

### Úkol 3: Tři malé incidenty

**3a.** Michal se hlásil z Berlína. Jaké zařízení a jaké ověření použil? Stačí ti k rozhodnutí samotná data?

**3b.** Alert na `zk-nb-12` tvrdí, že program byl zastaven. Najdeš po něm stopu v procesech nebo souborech?

**3c.** Eva nahlásila zprávu jako nezávadnou. Byla mezi příjemci podvodné faktury? A víš vůbec, kterou zprávu nahlásila?

<details><summary>Nápověda 1: Michal</summary>

Název zařízení je v dynamickém sloupci: `DeviceDetail.displayName`. Porovnej čas posledního přihlášení z Prahy a prvního z Berlína. Potom si znovu přečti komentář u incidentu 4105.
</details>

<details><summary>Nápověda 2: prázdný výsledek je také výsledek</summary>

Prázdná tabulka neřekne, jestli program chybí, nebo jestli chybí data. Spočítej proto vedle sebe všechny události zařízení (`count()`) a ty s programem (`countif(...)`).
</details>

<details><summary>Nápověda 3: Eva</summary>

Napodobenina firemní domény má navíc pomlčku: `zelena-kancelar.example`.
</details>

### Úkol 4: Rozsah velkého útoku

**4a.** Najdi zařízení, na které se někdo přihlásil z jiného zařízení a které **není** v žádném alertu.

**4b.** Kolik dat odešlo na řídicí server a odkud?

**4c.** Co se dělo v Microsoft 365 z adresy `198.51.100.23`?

<details><summary>Nápověda 1: co v alertech chybí</summary>

`join kind=leftanti` nechá jen řádky zleva, které vpravo nemají protějšek.
</details>

<details><summary>Nápověda 2: dva řádky, jeden útok</summary>

Podívej se do `kontextFirmy` v `incident.json`. Kdo se na server hlásí běžně a který účet by se tam z notebooku hlásit neměl?
</details>

<details><summary>Nápověda 3: řídicí server</summary>

Adresu máš v entitách incidentu 4103. Odeslané bajty jsou ve sloupci `SentBytes`.
</details>

### Úkol 5: Je útok zastavený? (5. listopadu)

Třemi krátkými dotazy ověř účty, napadený notebook a pravidlo ve schránce. Napiš si, co z toho už někdo vyřešil a co ne.

<details><summary>Nápověda</summary>

Porovnej data s komentářem helpdesku u incidentu 4103. V logu serverů je zařízení ve sloupci `WorkstationName`. Hledej také, zda se pravidlo někdy smazalo.
</details>

### Úkol 6: Triage

Vyplň [triage.md](triage.md): pořadí, klasifikaci v názvosloví obou portálů, sloučení a chybný komentář.

<details><summary>Nápověda 1: pořadí</summary>

Závažnost je začátek, ne odpověď. Zeptej se: Běží to ještě? Co je v sázce? Kolik lidí a zařízení se to týká?
</details>

<details><summary>Nápověda 2: True positive, nebo něco jiného</summary>

Dvě otázky. Stalo se to, co detekce tvrdí? Pokud ano, bylo to očekávané? Falešný poplach je jen tam, kde se spletla detekce nebo data.
</details>

<details><summary>Nápověda 3: sloučení</summary>

Porovnej u obou incidentů **Assigned to**, **Classification** a **Determination**. Jedno z nich se liší.
</details>

### Úkol 7: Případ a úkoly

Vyplň [pripad.md](pripad.md). Každý úkol má jednoho vlastníka, termín a způsob, jak poznáš, že je hotový. Nakonec napiš, co patří do samostatného generic case.

<details><summary>Nápověda 1: pořadí úkolů</summary>

Nejdřív zastav šíření, potom zajisti důkazy, teprve pak maž a nakonec obnovuj.
</details>

<details><summary>Nápověda 2: reset hesla nestačí</summary>

Kdo je přihlášený, může zůstat přihlášený. A kde Lucie zadávala nové heslo?
</details>

<details><summary>Nápověda 3: který typ případu</summary>

Incident case vzniká z incidentů a má Severity. Generic case založíš ručně pro práci mimo reakci na incident a má Priority.
</details>

### Úkol 8: Závěrečná zpráva

Vyplň [zaverecna-zprava.md](zaverecna-zprava.md). Shrnutí pro vedení má nejvýš pět vět a žádnou odbornou zkratku. Co neumíš doložit, patří do části *Co nevíme*.

<details><summary>Nápověda</summary>

Zkus shrnutí přečíst nahlas někomu, kdo nedělá v IT. Smíš zprávu uzavřít jako Resolved? Vrať se k úkolu 5.
</details>

## Jak poznáš, že je hotovo

- ☐ Máš 8 alertů, 16 důkazů a 4 entity, které jsou ve dvou alertech.
- ☐ Víš, že password spray jednou uspěl, a umíš říct komu a kdy.
- ☐ Umíš jednou větou říct, proč incidenty 4101 a 4103 patří k sobě a co před sloučením změnit.
- ☐ V rozsahu máš souborový server, přestože na něj žádný alert neukazuje.
- ☐ Víš, že ze serveru odešlo asi 46,3 MB a ze SharePointu se stáhlo 24 souborů.
- ☐ Každý z pěti incidentů má klasifikaci pro oba portály, nebo důvod, proč ji ještě mít nemůže.
- ☐ Každý úkol má vlastníka, termín a důkaz hotovosti.
- ☐ Velký incident jsi **nenastavil** na Resolved a víš proč.
- ☐ Zpráva odlišuje, co víš, od toho, co si jen myslíš.

Řešení: [dotazy](solution/reseni.kql.md), [triage](solution/triage.md), [případ a úkoly](solution/pripad.md), [závěrečná zpráva](solution/zaverecna-zprava.md).
