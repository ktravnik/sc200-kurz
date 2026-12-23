# Lab 05: Vlastní detekční pravidlo a MITRE ATT&CK

*Navazuje na lekce [11](../../lekce-11.md) a [12](../../lekce-12.md). Z jednorázového loveckého dotazu uděláš pravidlo, které hlídá samo, a zjistíš, kde ještě nehlídá nikdo.*

> **Cíl:** Připravíš tři dotazy pro custom detection rule, ke každému navrhneš frekvenci, impacted assets, akce a techniku MITRE ATT&CK. Nakonec sestavíš tabulku pokrytí celého útoku.

**Pokryté cíle zkoušky**, doména *Manage a security operations environment* (40–45 %):

- *Create custom detection rules by using Advanced Hunting in Microsoft Defender XDR*
- *Manage custom detection rules in Microsoft Defender XDR* (první běh, frekvence, deduplikace)
- *Analyze attack vector coverage by using the MITRE ATT&CK matrix*

**Čas:** asi 100 minut. Úkoly 1–4 zaberou zhruba hodinu, dají se dělat zvlášť.

## O co jde

Lovecký dotaz spustíš jednou a výsledek čteš ty. Pravidlo běží pořád a jeho výsledek čte stroj: podle sloupců pozná zasažené zařízení, složí alert a může samo zasáhnout. Dotaz, který člověku stačí, proto pravidlu stačit nemusí.

Připravíš tři pravidla:

| Pravidlo | Co hledá | Tabulka |
|---|---|---|
| **A** | Office spustil příkazový řádek nebo PowerShell | `DeviceProcessEvents` |
| **B** | opakovaná neúspěšná přihlášení k jednomu účtu | `DeviceLogonEvents` |
| **C** | několik průzkumných nástrojů na jednom zařízení | `DeviceProcessEvents` |

## Co potřebuješ

- přečtené lekce 11 a 12, z KQL `where`, `project`, `summarize` a `arg_max`
- [ukoly.kql](ukoly.kql): zadání a kostry dotazů
- [navrh-pravidla.md](navrh-pravidla.md): formulář pro nastavení pravidel
- [pokryti.md](pokryti.md): prázdná tabulka pokrytí
- jednu ze dvou cest níže

Licenci ani předplatné nepotřebuješ, pravidla navrhneš na papíře. Soubor `SOLUTION-pribeh.md` ve složce `labs/data` nech zavřený, dokud nebudeš hotový.

### Offline cesta

1. Otevři `Hra-SC-200.html` a v ní pískoviště KQL. Tabulky už jsou nahrané.
2. Vlož jeden dotaz a spusť ho.

### Online cesta

1. Otevři https://dataexplorer.azure.com/freecluster (vlastní cluster zdarma), nebo cluster `help`: https://dataexplorer.azure.com/clusters/help/databases/Samples. Přihlas se účtem Microsoft.
2. V `labs/data/data.kql` zkopíruj celý blok `let` tabulky, kterou úkol používá:

   | Tabulka | Řádky v `data.kql` | Úkoly |
   |---|---|---|
   | `DeviceProcessEvents` | 260–346 | 1, 2, 4, 6, 8 |
   | `DeviceNetworkEvents` | 347–422 | bonus |
   | `DeviceLogonEvents` | 423–465 | 3, 8 |
   | `AlertInfo` | 874–883 | 7 |

3. Hned pod `];` napiš dotaz, bez prázdného řádku mezi nimi. Úkol 8 potřebuje bloky dva, vlož je pod sebe.
4. Označ blok i dotaz a spusť.

### Dvě věci, které jsou tu jinak než v portálu

**Čas.** Data jsou z 2.–5. 11. 2026, proto do cvičných dotazů piš pevné období:

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| count
```

Má vyjít **85**. Do skutečného pravidla tenhle filtr nepatří: data podle lookbacku předem vybere služba.

**`ReportId`.** Pravidlo nad tabulkami Defender for Endpoint má vracet i `ReportId`. Cvičná data ho neobsahují, takže dotaz s ním tady skončí chybou. Ke každému pravidlu si proto napiš dvě verze: **cvičnou** (spustíš ji) a **pro portál** (s `ReportId`, bez filtru času).

## Úkoly

### Úkol 1: Lovecký dotaz (10 minut)

Hypotéza: *Útočník na některém počítači spustil PowerShell.*

1. Spočítej spuštění `powershell.exe` podle toho, který proces je vyvolal.
2. Ke každé skupině přidej počet zařízení a počet spuštění s `EncodedCommand` v příkazové řádce.
3. Rozhodni: je kódovaný příkaz sám o sobě dobrý základ pravidla?

<details><summary>Nápověda</summary>

- Rodičovský proces je v `InitiatingProcessFileName`.
- Podmíněné počítání: `countif(ProcessCommandLine has "EncodedCommand")`.
- Podívej se, kolik kódovaných spuštění patří nástroji na správu zařízení.

</details>

### Úkol 2: Z lovu pravidlo A (15 minut)

1. Zuž dotaz tak, aby místo podoby příkazu hledal **podezřelého rodiče**: program Office, který spustil `powershell.exe` nebo `cmd.exe`. Má zbýt jeden řádek.
2. Projdi [doporučené sloupce](#povinné-sloupce-na-jednom-místě) a doplň do `project` vše, co data obsahují.
3. Napiš verzi pro portál.

<details><summary>Nápověda 1: rodiče</summary>

V datech najdeš `winword.exe`, `excel.exe`, `powerpnt.exe` a `outlook.exe`. Seznam bez ohledu na velikost písmen zapíšeš `in~ (...)`.

</details>

<details><summary>Nápověda 2: portál</summary>

Smaž řádek s `between` a do `project` přidej `ReportId`. Pro akce nad uživatelem přidej i `AccountSid` a `AccountObjectId`; dokumentované jsou, jen v cvičných datech chybí. Nenechávej v dotazu komentáře, vyřadily by ho z frekvence Continuous (NRT).

</details>

#### Povinné sloupce na jednom místě

Dokumentace je označuje jako **doporučené**. Bez nich ale přijdeš o důležité části alertu, proto je ber jako povinné.

| Sloupec | K čemu je |
|---|---|
| `Timestamp` (nebo `TimeGenerated`) | čas alertu; bez něj se použije okno lookbacku |
| `DeviceId` a `ReportId` | u tabulek Defender for Endpoint: skupina zařízení a strom procesů |
| `Timestamp` a `ReportId` ze stejné události | u ostatních tabulek Defenderu: odkaz na původní událost |
| identifikátor aktiva, např. `DeviceId`, `DeviceName`, `AccountUpn`, `AccountSid`, `RecipientEmailAddress` | automatické mapování impacted asset |

### Úkol 3: Pravidlo B a ztracené sloupce (15 minut)

Tenhle dotaz vychází z příkladu v dokumentaci, jen má pevné období:

```kql
DeviceLogonEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ActionType == "LogonFailed"
| summarize FailedCount = count() by AccountName, DeviceName
| where FailedCount > 5
```

1. Spusť ho. Proč nic nevrátí? Dočasně smaž poslední řádek a zvol práh podle dat.
2. Které doporučené sloupce po `summarize` zmizely? Vrať je pomocí `arg_max`.
3. Přidej, **odkud** pokusy přišly. Které zařízení je cíl a které zdroj?

<details><summary>Nápověda</summary>

- Kdo má jeden neúspěch, nejspíš se jen překlepl.
- `arg_max(Timestamp, RemoteDeviceName, RemoteIP)` vrátí čas poslední události a z téhož řádku i další sloupce.
- `DeviceId` dej za `by`, tím ve výsledku zůstane.

</details>

### Úkol 4: Frekvence a lookback (15 minut)

Pravidla nad daty Defender XDR mají lookback pevně daný frekvencí:

| Frequency | Lookback |
|---|---|
| Every 24 hours | 30 dní |
| Every 12 hours | 48 hodin |
| Every 3 hours | 12 hodin |
| Every hour | 4 hodiny |

Word spustil PowerShell 3. 11. v 08:41:07. První průzkumný příkaz přišel v 09:05:10.

1. Kolik hodinových běhů uvidí stejnou událost? Pro výpočet předpokládej běhy v celou hodinu.
2. Kolik z toho vznikne alertů?
3. O kolik se alert v nejhorším případě zpozdí u každé frekvence? Začátek běhů si v custom detection vybrat nemůžeš.
4. Které z pravidel A a B splňuje podmínky **Continuous (NRT)** a kterému se hodí běh po hodině?

<details><summary>Nápověda 1: běhy</summary>

Běh v 09:00 vidí události od 05:00 do 09:00. V KQL seznam běhů vyrobí `range(bin(Timestamp, 1h) + 1h, bin(Timestamp, 1h) + 4h, 1h)` a `mv-expand` z něj udělá řádky.

</details>

<details><summary>Nápověda 2: alerty</summary>

Když se shodují entity, custom details i dynamické texty, služba duplicity spojí. Zamysli se, co by se stalo, kdybys do custom details dal počet pokusů, který mezi běhy roste.

</details>

<details><summary>Nápověda 3: NRT</summary>

Jediná tabulka, žádný `join` ani `union`, žádný komentář, jen podporované operátory a GA sloupce. Splnit podmínky ale neznamená, že se frekvence hodí: má pravidlo reagovat na jednu událost, nebo něco počítat?

</details>

### Úkol 5: Assets a akce (15 minut)

Vyplň [navrh-pravidla.md](navrh-pravidla.md) pro pravidla A a B. U každé akce napiš, co by na těchto konkrétních datech udělala.

Nejdřív si odpověz na tři otázky:

- Akce **Isolate device** zasáhne zařízení ve sloupci `DeviceId`. Které to je u pravidla A a které u pravidla B?
- **Quarantine file** bere soubor podle `SHA1`. Čí hash by to byl u pravidla A?
- Po **Create** pravidlo hned proběhne nad posledními 30 dny. Co to znamená pro automatické akce?

<details><summary>Nápověda</summary>

- U pravidla B se podívej na sloupce `DeviceName` a `RemoteDeviceName`.
- `SHA1` v `DeviceProcessEvents` patří spuštěnému procesu, ne dokumentu.
- Účet `svc-zaloha` se na server hlásí i sám: vyhledej ho v `DeviceLogonEvents` a podívej se na čas 01:00.

</details>

### Úkol 6: Pravidlo C (10 minut)

Na jednom počítači se krátce po sobě spustily nástroje, které zjišťují, kdo jsem a co je v síti. Najdi zařízení, kde běžely **aspoň tři různé** z nich: `whoami.exe`, `net.exe`, `nltest.exe`. Výsledek ať má jeden řádek na zařízení a zachované doporučené sloupce.

<details><summary>Nápověda</summary>

`dcount(FileName)` spočítá různé nástroje, `make_set(FileName)` je vypíše. Zbytek vrátí `arg_max`, stejně jako u pravidla B.

</details>

### Úkol 7: Co už někdo hlídá (10 minut)

V `AlertInfo` jsou alerty, které vytvořily produkty Microsoftu. Vypiš ke každému čas, název a techniku. Alerty bez techniky vynech.

<details><summary>Nápověda</summary>

`AttackTechniques` je text s JSON polem. Převeď ho přes `parse_json()` a rozbal: `mv-expand Technika = Pole to typeof(string)`.

</details>

### Úkol 8: Tabulka pokrytí (10 minut)

1. Doplň [pokryti.md](pokryti.md). Jméno techniky ber z tabulky níže, nic si nevymýšlej.
2. Jedním dotazem ověř, že pravidla A, B i C v datech opravdu něco najdou.
3. Vyber jednu zbylou díru a napiš větu, čím bys ji zaplnil.

| Taktika | Technika | Kde je v podkladech |
|---|---|---|
| Initial Access | T1078 Valid Accounts | dokumentace, lekce 12 |
| Execution | T1059 Command and Scripting Interpreter, T1059.001 PowerShell | dokumentace, `AlertInfo` |
| Defense Evasion | T1564.008 Email Hiding Rules | `AlertInfo` |
| Credential Access | T1110 Brute Force, T1110.001 Password Guessing, T1110.003 Password Spraying | dokumentace, `AlertInfo` |
| Discovery | T1018 Remote System Discovery, T1069.002 Domain Group, T1087.004 Cloud Account | dokumentace |
| Lateral Movement | T1021 Remote Services | dokumentace, lekce 18 |
| Collection | T1213.002 Sharepoint | `AlertInfo` |
| Command and Control | T1071 Application Layer Protocol, T1071.001 Web Protocols | dokumentace, `AlertInfo` |
| Exfiltration | T1041 Exfiltration Over C2 Channel | dokumentace |

Jeden krok útoku v podkladech techniku nemá. Nech u něj „není v podkladech“ a zkus si ji sám dohledat na https://attack.mitre.org/.

**Proč tabulku děláš ručně?** Matice v Sentinelu počítá aktivní analytická pravidla, scheduled a NRT. Zobrazení custom detections je v dokumentaci vedené jako *Planned*. Pravidla A, B a C bys v ní zatím hledal marně.

### Bonus: Pravidlo D

Server nemá co navazovat spojení do internetu. Najdi v `DeviceNetworkEvents` zařízení s názvem od `zk-srv`, která se připojila na veřejnou adresu. Který krok útoku tím pokryješ?

## Máš-li Defender XDR (nepovinné)

1. V **Advanced hunting** vlož portálovou verzi pravidla A a spusť ji.
2. Zvol **Create detection rule** a projdi **General → Alert settings → Incident settings → Automated actions → Scope → Review and create**.
3. Automatické akce nech vypnuté. Potřebuješ oprávnění **Security settings (manage)** nebo roli **Security Administrator**; samotný **Security Operator** stačí jen při vypnutém RBAC v Defender for Endpoint.
4. Cvičná data v portálu nejsou, alert proto nečekej. Pravidlo po cvičení vypni přes **Turn off**, nebo smaž.

## Hotovo, když

- ☐ pravidla A, B i C vrátí po jednom řádku
- ☐ každý z nich obsahuje `Timestamp`, `DeviceId` a identifikátor uživatele nebo účet, portálová verze navíc `ReportId`
- ☐ umíš říct, proč hodinové pravidlo vidí událost čtyřikrát a alert je jen jeden
- ☐ víš, proč by **Isolate device** u pravidla B odpojilo špatné zařízení
- ☐ v tabulce pokrytí má každý řádek stav a aspoň jedna díra má návrh řešení

Pak porovnej s řešením: [dotazy](solution/reseni.kql.md), [návrh pravidel](solution/navrh-pravidla.md), [pokrytí](solution/pokryti.md). Jiná volba není chyba, pokud ji umíš obhájit.

## Když to nejde

| Co vidíš | Co zkontrolovat |
|---|---|
| Sloupec `ReportId` neexistuje | Spouštíš verzi pro portál. Tady použij cvičnou. |
| Po `summarize` chybí sloupec | Patří do `arg_max(...)`, nebo za `by`. |
| Prázdný výsledek | Rok 2026 a měsíc 11 v `datetime(...)`, práh, překlep v názvu procesu. |
| Online chyba hned na začátku | Prázdný řádek mezi `];` a dotazem, nebo chybí blok `let`. |

## Zdroje

- [Create custom detection rules](https://learn.microsoft.com/en-us/defender-xdr/custom-detection-rules)
- [Manage custom detection rules](https://learn.microsoft.com/en-us/defender-xdr/custom-detection-manage)
- [Compare analytics rules and custom detections](https://learn.microsoft.com/en-us/azure/sentinel/compare-analytics-rules-custom-detections)
- [View MITRE ATT&CK coverage](https://learn.microsoft.com/en-us/azure/sentinel/mitre-coverage)
