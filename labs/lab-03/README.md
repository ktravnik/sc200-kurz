# Lab 03: Phishing: od e-mailu k zařízení

*Projdeš pět tabulek a z jednotlivých řádků složíš celý příběh útoku.*

> **Cíl:** Od podvodného e-mailu se dostaneš ke kliknutí, přihlášení, procesům a síťovým spojením. Na konci máš časovou osu a seznam zasažených entit, tedy účtů, zařízení, adres a souborů.
>
> **Lekce:** 04 (Advanced hunting) a 17 (Defender for Office 365). Hodí se i `join` a `union` z lekce 03. K e-mailové části se můžeš vrátit po lekci 17.
>
> **Čas:** asi 90 minut, bonusy 15 minut navíc.

Pokryté cíle zkoušky:

- Identify the appropriate table to use in a KQL query
- Create Advanced Hunting queries
- Identify threats by using Kusto Query Language (KQL)
- Investigate and remediate threats by using Microsoft Defender for Office 365, including automatic attack disruption (jen vyšetřovací část)

## Situace

Pracuješ v SOC firmy Zelená kancelář s.r.o. Je 6. listopadu 2026. Filip Marek a Hana Růžičková našli v nevyžádané poště fakturu, kterou nikdo nečekal. Zjisti, komu ještě přišla, jestli na ni někdo klikl a co se stalo potom.

Firma, lidé i adresy jsou vymyšlené. Místo škodlivých příkazů je v datech jen zástupný text.

```mermaid
flowchart LR
    A["EmailEvents<br/>kdo zprávu dostal"] --> B["UrlClickEvents<br/>kdo klikl"]
    B --> C["SigninLogs<br/>kdo se hlásil a odkud"]
    B --> D["DeviceProcessEvents<br/>co se spustilo"]
    D --> E["DeviceNetworkEvents<br/>kam se to připojilo"]
    C --> F["Časová osa a entity"]
    E --> F
```

Každá šipka znamená údaj, který si neseš do další tabulky:

| Z tabulky | Neseš si | Do tabulky a sloupce |
|---|---|---|
| EmailEvents | `NetworkMessageId`, `RecipientEmailAddress` | UrlClickEvents: `NetworkMessageId`, `AccountUpn` |
| UrlClickEvents | `AccountUpn` a čas kliknutí | SigninLogs: `UserPrincipalName`, `TimeGenerated` |
| UrlClickEvents | `AccountUpn` a čas kliknutí | DeviceProcessEvents: `AccountUpn`, `Timestamp` |
| DeviceProcessEvents | `DeviceName`, název procesu | DeviceNetworkEvents: `DeviceName`, `InitiatingProcessFileName` |

## Co potřebuješ

- [dotazy.md](dotazy.md): rozpracované dotazy s mezerami `____`
- [casova-osa.md](casova-osa.md) a [zasazene-entity.md](zasazene-entity.md): prázdné šablony, které vyplníš
- pískoviště KQL (offline), nebo prohlížeč a účet Microsoft (online)

Do `labs/data/SOLUTION-pribeh.md` a do složky `solution/` se zatím nedívej.

## Krok za krokem

### 1. Připrav si prostředí

**Offline cesta (doporučená):**

1. Otevři `Hra-SC-200.html` v prohlížeči a přejdi do pískoviště KQL. Tabulky jsou v něm už nahrané.
2. Spusť zkušební dotaz níže.

**Online cesta:**

1. Otevři https://dataexplorer.azure.com/freecluster a přihlas se účtem Microsoft. Vlastní free cluster nepotřebuje předplatné Azure ani kartu. Druhá možnost je veřejný cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples
2. Otevři `labs/data/data.kql` a najdi blok své tabulky. Začíná `let EmailEvents = datatable(` a končí řádkem `];`.
3. Celý blok vlož do editoru a hned pod něj dotaz. Mezi blokem a dotazem **nenech prázdný řádek**, editor by je vzal jako dva různé dotazy.
4. Používá-li dotaz víc tabulek, vlož pod sebe blok každé z nich.
5. Klikni do dotazu a spusť ho přes **Run** nebo *Shift* + *Enter*.

Zkušební dotaz:

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Očekávaný výsledek: jeden řádek s hodnotou 76.

**Pozor na čas.** Data jsou z 2. až 5. listopadu 2026, proto piš `between (datetime(...) .. datetime(...))`. S `ago(7d)` bys online nemusel dostat nic. Všechny časy jsou v UTC.

### 2. Projdi úkoly po řadě

U každého úkolu nejdřív odhadni, kolik řádků čekáš. Potom doplň dotaz v `dotazy.md`, spusť ho a zapiš, co jsi zjistil. Nálezy přenášej rovnou do šablon.

### 3. Uzavři případ

Dopiš souhrn v pěti větách a seznam toho, co z dat neplyne. Teprve potom porovnej výsledek se složkou `solution/`.

## Úkoly

### Úkol 1: Která doména posílá phishing? (EmailEvents)

Spočítej příchozí zprávy podle domény odesílatele. Kolik jich bylo, kolik jich došlo do doručené pošty a kolik má verdikt Phish? Podívej se pozorně, jak se podezřelá doména píše.

<details><summary>Nápověda</summary>

Příchozí pošta má `EmailDirection == "Inbound"`. Podmíněný počet dělá `countif()`. Sloupec s doménou je `SenderFromDomain`.
</details>

### Úkol 2: Kdo zprávu dostal a kde skončila? (EmailEvents)

Vypiš všechny příjemce kampaně. Kolik kopií leží v doručené poště?

<details><summary>Nápověda</summary>

Nefiltruj podle `ThreatTypes`. Část kopií verdikt nemá, a právě ty jsou nebezpečné. Filtruj podle domény z úkolu 1. Umístění je v `DeliveryLocation`.
</details>

### Úkol 3: Kdo klikl? (EmailEvents → UrlClickEvents)

Spoj zprávy s kliknutími. Kdo klikl, kdy a pustila ho ochrana Safe Links dál?

<details><summary>Nápověda 1</summary>

Použij `join kind=inner`. Jeden klíč je `NetworkMessageId`.
</details>

<details><summary>Nápověda 2: vyšlo mi šest řádků</summary>

Hromadná zpráva má u všech příjemců stejné `NetworkMessageId`, takže se jedno kliknutí spárovalo se všemi. Přidej druhý klíč: `$left.RecipientEmailAddress == $right.AccountUpn`.
</details>

### Úkol 4: Přihlásil se místo něj někdo jiný? (SigninLogs)

Vypiš přihlášení účtu od chvíle kliknutí. Které řádky nesedí a proč? Druhým dotazem zjisti, kdo další se hlásil z podezřelé adresy. Souvisí s tímhle phishingem?

<details><summary>Nápověda 1</summary>

`SigninLogs` je tabulka Sentinelu a čas má v `TimeGenerated`. `ResultType` je text, úspěch je `"0"`.
</details>

<details><summary>Nápověda 2: jak poznat podezřelé přihlášení</summary>

Porovnej zemi (`Location`), požadavek na MFA (`AuthenticationRequirement`) a riziko (`RiskLevelDuringSignIn`). U druhého účtu porovnej čas přihlášení s časem, kdy phishing dorazil.
</details>

### Úkol 5: Co se spustilo na počítači? (DeviceProcessEvents)

Najdi procesy účtu po kliknutí. Který program spustil který? Jeden řádek je běžný šum, poznáš ho?

Druhým dotazem ověř, jestli se PowerShell s `EncodedCommand` spouští i jinde ve firmě a kdo ho tam spouští.

<details><summary>Nápověda</summary>

`FileName` je nový proces, `InitiatingProcessFileName` ten, který ho spustil. Kancelářský program běžně nespouští PowerShell. U podezřelého řádku si přečti i `InitiatingProcessCommandLine`, je v něm název dokumentu.
</details>

### Úkol 6: Kam se počítač připojil? (DeviceNetworkEvents)

Na jakou adresu se podezřelý proces připojoval, kolikrát a jak pravidelně? Připojilo se na ni i jiné zařízení? Pokud ano, jak se tam útočník dostal a co tam běželo?

<details><summary>Nápověda 1</summary>

`DeviceNetworkEvents` nemá sloupec `FileName`. Proces hledej v `InitiatingProcessFileName`. Pravidelnost odhadneš z prvního a posledního času a z počtu spojení.
</details>

<details><summary>Nápověda 2: druhé zařízení</summary>

Vynech filtr na `DeviceName` a filtruj jen `RemoteIP`. Cestu mezi počítači ukáže spojení s `RemoteIPType == "Private"`. Port 3389 je vzdálená plocha.
</details>

### Úkol 7: Slož časovou osu (všech pět tabulek)

Jedním dotazem s `union` seřaď hlavní události podle času a přepiš je do [casova-osa.md](casova-osa.md).

<details><summary>Nápověda</summary>

Každou tabulku převeď přes `project` na stejné čtyři sloupce: `Cas`, `Zdroj`, `Kde`, `Udalost`. Čas je jednou v `Timestamp`, jednou v `TimeGenerated`, proto ho přejmenuj. Opakovaná spojení shrň přes `summarize`, ať osu nezahltí.
</details>

### Úkol 8: Sepiš zasažené entity

Rozděl šest příjemců na ty, kdo klikli, kdo mají zprávu ve schránce a komu skončila v nevyžádané poště. Pak doplň [zasazene-entity.md](zasazene-entity.md) o zařízení, adresy a soubory.

<details><summary>Nápověda</summary>

`join kind=leftouter` nechá i příjemce bez kliknutí. Stav vytvoříš funkcí `case()`, prázdnou pravou stranu poznáš přes `isnotempty()`.
</details>

### Bonus

- **A:** Je adresa z úkolu 6 mezi indikátory v `ThreatIntelIndicators`? Dej pozor na sloupec `IsActive`.
- **B:** Mezi kliknutím a otevřením Wordu chybí jeden krok. Najdi ho v `DeviceFileEvents`.

## Jak poznáš, že je hotovo

- ☐ Víš, že kampaň měla 6 příjemců a 4 kopie došly do doručené pošty.
- ☐ Tvůj dotaz na kliknutí vrací právě 1 řádek.
- ☐ Podezřelá přihlášení účtu jsou 3: 1 úspěšné a 2 neúspěšná.
- ☐ Umíš ukázat řádek, kde Word spustil PowerShell, a vysvětlit, proč stejný přepínač jinde ve firmě nevadí.
- ☐ Máš počet spojení na řídicí server z notebooku (10) a víš, které druhé zařízení se tam připojilo.
- ☐ Časová osa začíná 3. 11. v 08:14:20 a končí 5. 11. v 07:51:40.
- ☐ V seznamu máš 2 zasažené účty a 2 zasažená zařízení, ke každému aspoň jeden důkaz.
- ☐ Umíš říct, proč druhý účet ze stejné adresy nepadl kvůli tomuto phishingu.
- ☐ Napsal jsi aspoň dvě věci, které z dat neplynou.

Řešení: [dotazy](solution/reseni.kql.md), [časová osa](solution/casova-osa.md), [entity](solution/zasazene-entity.md).

## Jak by to bylo v ostrém portálu

- Dotazy bys pouštěl v **Hunting > Advanced hunting**. `SigninLogs` tam uvidíš, jen když je k portálu připojený Microsoft Sentinel. Přihlášení uživatelů Entra má Defender i ve vlastní tabulce `EntraIdSignInEvents`.
- Cvičné tabulky mají jen část sloupců. Ostrá `EmailEvents` má i `LatestDeliveryLocation`, tedy poslední známé umístění. To je důležité, protože zprávu mohl po doručení přesunout ZAP (zero-hour auto purge). Akce po doručení hledej v `EmailPostDeliveryEvents`.
- Poštu vyšetříš i bez KQL v **Email & collaboration > Explorer** (Defender for Office 365 Plan 2). Přesun a mazání zpráv vyžaduje roli **Search and Purge**.
- Nález z dotazu přiřadíš k incidentu přes **Link to incident**.

## Časté chyby

1. **Hledáš jen podle verdiktu.** `ThreatTypes has "Phish"` najde 2 zprávy ze 6.
2. **Spojuješ jen přes `NetworkMessageId`.** Jedno kliknutí se rozmnoží na všechny příjemce.
3. **Pleteš si rodiče a potomka.** „PowerShell spuštěný Wordem“ má PowerShell ve `FileName`.
4. **Zastavíš se u prvního zařízení.** Podezřelou adresu vždy prohledej v celé firmě.
5. **Domněnku zapíšeš jako fakt.** Co žádný řádek nedokazuje, patří do části „Co z dat neplyne“.
