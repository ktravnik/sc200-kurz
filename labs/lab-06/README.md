# Lab 06: Ladění šumu a automatizace

*Navazuje na lekce 05 a 13. Dostaneš 27 alertů za čtyři dny. Zjistíš, které jsou šum, a zařídíš, aby zbytek dostal správný člověk.*

> **Cíl:** U každé skupiny alertů zvolíš jedno z pěti opatření a doložíš ho dotazem. Pak seřadíš pět automation rules a nakreslíš tok playbooku.

- **Cíle zkoušky:**
  - *Configure alerts in Microsoft Defender XDR, including tuning, suppression, and correlation*
  - *Create and configure automation rules in Microsoft Sentinel*
  - *Create and configure Microsoft Sentinel playbooks*
- **Doména:** *Manage a security operations environment* (40–45 %)
- **Čas:** asi 90 minut

## O co jde

Když je alertů moc, důležitý se mezi nimi ztratí. Nejde ale jen o to, aby jich bylo méně. **Špatně nastavené ladění schová i útok.** Proto se u každého zásahu ptej: co všechno tím přestanu vidět?

| Kód | Opatření | Kdy ho zvolit |
|---|---|---|
| `TUNING` | **Alert tuning** v Defender XDR | Vestavěná detekce trvale hlásí známou neškodnou věc. Dotaz detekce upravit nemůžeš. |
| `SUPPRESSION` | **Stop running query after alert is generated** v analytickém pravidle | Pravidlo je správné, ale stejnou událost hlásí při každém běhu znovu. |
| `AUTOMATION` | **Automation rule** v Sentinelu | Incident má vzniknout, ale má se roztřídit: vlastník, tag, závažnost, uzavření. Umí i dočasnou výjimku. |
| `PLAYBOOK` | **Playbook** v Logic Apps, který spustí automation rule | Reakce má víc kroků nebo sahá mimo Sentinel: tiket, zpráva, zákaz účtu. |
| `DOTAZ` | Úprava KQL v našem vlastním pravidle | Pravidlo je napsané špatně a chytá, co nemá. |

**Pozor na slovo suppression.** Alert tuning je nový název pro dřívější *alert suppression* v Defenderu. Defender for Endpoint má navíc samostatnou stránku **Alert suppression** a odmlka analytického pravidla se v Sentinelu také jmenuje *suppression*. V tomto labu znamená `SUPPRESSION` vždy tu odmlku.

## Co potřebuješ

- přečtené lekce 05 a 13; lab 04 pomůže s pojmy lookback a práh
- [alerty.csv](alerty.csv): 27 alertů, otevřeš je v Excelu nebo v textovém editoru
- formuláře [rozhodnuti.md](rozhodnuti.md) a [navrh.md](navrh.md)
- jednu ze dvou cest níže

Předplatné Azure ani Sentinel nepotřebuješ.

**Odkud alerty jsou:** osm s `AlertId` začínajícím `zk` najdeš v tabulce `AlertInfo`. Devatenáct s `cviceni-` je pro tento lab vymyšlených, ale každý stojí na skutečných řádcích v cvičných logách. Sloupec `CvicnyKontext` obsahuje to, co by ti v práci řekli kolegové.

### Offline cesta

Otevři `Hra-SC-200.html` a v ní pískoviště KQL. Tabulky už jsou nahrané, stačí psát dotaz. Samotný soubor `alerty.csv` v pískovišti není, ten si čti vedle.

### Online cesta

1. Otevři https://dataexplorer.azure.com/freecluster (vlastní cluster zdarma), nebo cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples. Přihlas se účtem Microsoft.
2. V `labs/data/data.kql` najdi blok tabulky, kterou úkol používá. Začíná `let NázevTabulky = datatable(` a končí `];`. Zkopíruj ho celý.
3. Blok vlož do editoru a hned pod něj napiš dotaz. Mezi blokem a dotazem nenech prázdný řádek. Když úkol používá dvě tabulky, vlož oba bloky.
4. Před spuštěním označ bloky i dotaz dohromady.

| Úkol | Tabulky |
|---|---|
| 2 | `DeviceProcessEvents` |
| 3 | `ThreatIntelIndicators`, `CommonSecurityLog` |
| 4 | `Syslog` |
| 5 | `SecurityEvent` |
| 6 | `SigninLogs` |
| 8 | `AlertEvidence` |

**Pozor na čas:** data jsou z 2.–5. 11. 2026. Piš pevná data, ne `ago()`. Zkouška, že máš data správně:

```kql
AlertInfo
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Má vyjít **8**. Online k tomu vlož blok `AlertInfo`.

## Úkoly

### Úkol 1: První třídění (10 minut)

Projdi `alerty.csv` a doplň čísla alertů do skupin A až L v `rozhodnuti.md`. Ke každé skupině si tužkou napiš první tip na opatření. Zatím bez dotazů.

<details><summary>Nápověda</summary>

Sleduj sloupec `Detekce`. U vestavěné detekce nemáš dotaz, který bys mohl opravit, takže `DOTAZ` ani `SUPPRESSION` nepřipadá v úvahu. U „naše Scheduled pravidlo“ naopak začni otázkou, jestli není chyba v něm.

</details>

### Úkol 2: Dva stejné názvy, dva různé příběhy (15 minut)

Alert *Suspicious PowerShell command line* je v CSV pětkrát.

1. V `DeviceProcessEvents` najdi spuštění `powershell.exe`, která mají v příkazu `EncodedCommand`. Seskup je podle nadřazeného procesu a účtu.
2. Navrhni podmínky pro alert tuning a ověř je dotazem: co by po nich zůstalo vidět?
3. Vyplň v `rozhodnuti.md` část o skupině G.

<details><summary>Nápověda 1: dotaz</summary>

Nadřazený proces je v `InitiatingProcessFileName`. Podmínky pravidla vyzkoušíš jako `where not(... and ...)`.

</details>

<details><summary>Nápověda 2: podmínky</summary>

Podmínka jen na **Alert title** by schovala všech pět alertů. Hledej, čím se čtyři liší od pátého. Pak použij **AND**, ne **OR**.

</details>

### Úkol 3: Indikátor, který už neplatí (15 minut)

Pravidlo *Spojení na adresu z threat intelligence* porovnává `ThreatIntelIndicators` s cílovou adresou ve firewallu. Hlásí každý den.

1. Spoj obě tabulky a spočítej spojení podle dne a adresy.
2. Podívej se na `IsActive`, `ValidFrom` a `ValidUntil`. Která adresa v pravidle nemá co dělat?
3. Oprav dotaz. Kolik ze čtyř denních alertů zbude?

<details><summary>Nápověda</summary>

- `ObservableKey == "ipv4-addr:value"` nechá jen IP adresy.
- Spojení: `join kind=inner (...) on $left.ObservableValue == $right.DestinationIP`
- Před `join` vyber z levé tabulky jen potřebné sloupce přes `project`. Jinak se `TimeGenerated` z firewallu přejmenuje na `TimeGenerated1`.
- Den dostaneš přes `startofday(TimeGenerated)`.

</details>

### Úkol 4: Jeden útok, čtyři alerty (10 minut)

1. V `Syslog` zjisti, kdy začal a skončil útok na SSH a kolik měl pokusů.
2. Pravidlo běží každých 15 minut a dívá se hodinu zpět. Proč vznikly čtyři alerty?
3. Jak dlouhou odmlku nastavíš a co tím riskuješ?

<details><summary>Nápověda</summary>

Běh ve 03:30 vidí události od 02:30 do 03:30, běh ve 03:45 od 02:45 do 03:45. Vypiš si na papír, které běhy útok ještě vidí. V KQL to spočítá `range(...)` a `mv-expand`, stejně jako v labu 04, úkolu 5.

</details>

### Úkol 5: Práh jedna (10 minut)

Pravidlo *Neúspěšné přihlášení k serveru* hlásí každý překlep v hesle.

1. V `SecurityEvent` spočítej události `4625` po hodinách podle účtu, adresy a serveru.
2. Zvol práh. Kolik ze sedmi alertů zbude a který to je?

<details><summary>Nápověda</summary>

`bin(TimeGenerated, 1h)` a potom `where Pokusu >= prah`. Práh dej mezi běžnou hodnotu a útok.

</details>

### Úkol 6: Výjimka pro Berlín (10 minut)

Michal Urban je na služební cestě. Rozhodni, jak s jeho alerty naložit, a hlavně jak úzkou výjimku udělat.

1. V `SigninLogs` seskup přihlášení Michala podle adresy, země a výsledku.
2. Co by se stalo, kdyby výjimka měla jedinou podmínku, a to jeho účet?

<details><summary>Nápověda</summary>

Všimni si adresy `203.0.113.77`. Znáš ji z alertu číslo 1.

</details>

### Úkol 7: Pořadí automation rules (15 minut)

V `navrh.md` seřaď pět pravidel. Ke každému dopiš podmínky a akce. Drž se tří faktů z lekce 13:

- Pozdější pravidlo vidí incident už **po úpravách** předchozím pravidlem.
- Na playbook pravidlo čeká **nejvýš 2 minuty**, pak se pokračuje dál.
- Stejné číslo Order nic nehlídá, pořadí je pak **náhodné**.

<details><summary>Nápověda 1: kdo první</summary>

Zeptej se: které pravidlo může incident **zavřít**? A co musí být hotové předtím, aby nezavřelo útok?

</details>

<details><summary>Nápověda 2: jak si pravidla předají zprávu</summary>

Tagem. První pravidlo přidá tag, další ho mají v podmínce. U „neobsahuje tag“ zvol **Collection of all tags**, protože **Any individual tag** platí, i když podmínku splní jediný jiný tag.

</details>

<details><summary>Nápověda 3: podle čeho nerozhodovat</summary>

Nepoužívej název incidentu, v Defender portal ho korelace může změnit. A nezavírej plošně vše se závažností *Informational*.

</details>

### Úkol 8: Tok playbooku (15 minut)

1. Dotazem nad `AlertEvidence` zjisti, které alerty nesou účet **i** IP adresu. To jsou vstupy, které playbook potřebuje.
2. Dokresli v `navrh.md` diagram playbooku „Napadený účet“.
3. Doplň tabulku oprávnění.

Diagram zobrazí třeba https://mermaid.live. Kdo chce zůstat offline, nakreslí ho na papír.

<details><summary>Nápověda 1: dotaz</summary>

Spoj tabulku samu se sebou přes `AlertId`: vlevo řádky s `EntityType == "User"`, vpravo s `EntityType == "Ip"`.

</details>

<details><summary>Nápověda 2: tok</summary>

Vzor je v lekci 13: tiket → zpráva do Teams → e-mail s volbami **Block** a **Ignore**. Block zakáže účet v Microsoft Entra ID a zablokuje IP na firewallu. Ignore zavře incident i tiket. Mysli i na incident, ve kterém žádný účet není.

</details>

### Úkol 9: Bilance (5 minut)

Dokonči `rozhodnuti.md` včetně posledního sloupce a spočítej, kolik z 27 alertů zbude po opatřeních a kolik jich dostane analytik SOC.

## Máš-li Sentinel nebo Defender (nepovinné)

- **Alert tuning:** **Settings > Microsoft Defender XDR > Alert tuning > Add new rule**. Prohlédni si podmínky a akce. Pravidlo neukládej, pokud nejsi v testovacím prostředí.
- **Automation rule:** **Microsoft Sentinel > Configuration > Automation**, pak **Create > Automation rule**. Podívej se na pole **Rule expiration** a **Order**.
- Cvičná data tam nejsou, alerty z tohoto labu proto neuvidíš.

## Hotovo, když

- ☐ každá skupina A až L má jedno opatření a u něj důkaz z dat
- ☐ tvoje pravidlo alert tuning schová čtyři alerty PowerShellu a pátý, z `zk-nb-07`, nechá být
- ☐ opravený dotaz na indikátory vrátí jen adresu `203.0.113.145`
- ☐ práh u neúspěšných přihlášení nechá jen účet `svc-zaloha`
- ☐ vysvětlíš, proč eskalace běží před výjimkou a playbook až nakonec
- ☐ v diagramu playbooku rozhoduje o zákazu účtu člověk a každá větev někde končí
- ☐ víš, která role patří Sentinelu, která identitě playbooku a která analytikovi

Pak porovnej s řešením: [dotazy](solution/reseni.kql.md), [rozhodnutí](solution/rozhodnuti.md) a [návrh](solution/navrh.md). Jiná volba není chyba, pokud ji obhájíš a neschová útok.
