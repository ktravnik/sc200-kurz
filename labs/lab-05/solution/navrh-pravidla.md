# Návrh custom detection rule: vzorové řešení

Dotazy s výsledky jsou v [reseni.kql.md](reseni.kql.md). Jiná volba může být také správná, důležitý je důvod. Úrovně Severity odpovídají těm, které vidíš v `AlertInfo`.

## Pravidlo A: Office spustil příkazový řádek nebo PowerShell

### 1. Kontrola dotazu

| Otázka | Odpověď |
|---|---|
| Vrací `Timestamp`? | Ano, přímo z události. |
| Vrací `DeviceId` a (v portálu) `ReportId`? | `DeviceId` ano, `ReportId` jen verze pro portál. |
| Který sloupec určí impacted asset? | `DeviceId` pro zařízení, `AccountUpn` pro uživatele. |
| Kolik řádků vrátí za čtyři dny? Vejde se do 150 alertů na běh? | Jeden, vejde se s velkou rezervou. |

### 2. General a Alert settings

| Pole | Volba | Proč |
|---|---|---|
| Detection name | Office spustil příkazový řádek nebo PowerShell | Jedinečný název, který říká, co se stalo. |
| Frequency | Continuous (NRT) | Stačí jediná událost a každá minuta se počítá: průzkum začal za 24 minut. Když portál NRT nepovolí, zvol Every hour. |
| Lookback, který z ní plyne | U NRT se nenastavuje, u Every hour 4 hodiny | U dat Defender XDR je lookback pevný. |
| Alert title | `{{InitiatingProcessFileName}} spustil {{FileName}} na {{DeviceName}}` | Přesně tři sloupce, víc jich být nesmí. |
| Severity | High | Za čtyři dny žádný falešný nález a začátek celého útoku na zařízení. |
| Tactic | Execution | Útočník spouští svůj příkaz. |
| Techniques / Sub-techniques | T1059 Command and Scripting Interpreter / T1059.001 PowerShell | Podtechnika sedí na nález. Pro `cmd.exe` platí jen nadřazená T1059. |
| Recommended actions | Ověř dokument v `InitiatingProcessCommandLine`, další procesy na zařízení a kdo dostal stejný e-mail. | Analytik ví, kde začít. |

| Custom detail (Key) | Sloupec (Parameter) |
|---|---|
| Dokument | `InitiatingProcessCommandLine` |

`ProcessCommandLine` mezi custom details nedávej. Kódovaný příkaz může být dlouhý a po překročení 4 KB se zahodí celé pole custom details.

### 3. Entity mapping

| Skupina | Entita | Sloupec z dotazu |
|---|---|---|
| Impacted Assets | Device | `DeviceId` |
| Impacted Assets | User | `AccountUpn` |
| Related Evidence | Process | `ProcessCommandLine` |

U dat Defender XDR se entity vyberou automaticky, ty je jen zkontroluješ. Dostupné identifikátory procesu ukáže nabídka **Identifier**.

### 4. Incident settings a Scope

| Pole | Volba | Proč |
|---|---|---|
| Alert grouping | Zapnuto, 5 hodin, shoda všech entit | Opakované spuštění na stejném zařízení je jeden případ. Funkce je v Preview. |
| Scope | All devices | Phishing může otevřít kdokoli. Až zapneš izolaci, zvaž pravidlo jen pro skupinu notebooků: rozsah omezuje i cíle akcí. |

### 5. Automated actions

| Akce | Volba | Co by na našich datech udělala |
|---|---|---|
| Collect investigation package | Ano | Sebrala by ze `zk-nb-07` balíček pro vyšetřování. Práci uživateli nepřeruší. |
| Isolate device | Později | Odpojila by `zk-nb-07`, tedy správné zařízení, a přerušila spojení na řídicí server. Zapni ji, až pravidlo na delší historii neukáže falešné nálezy. |
| Quarantine file | Ne | `SHA1` patří spuštěnému procesu, tedy samotnému `powershell.exe`. Škodlivý je dokument. |
| Mark user as compromised | Ne | Nález dokazuje problém na zařízení, ne ukradené heslo. O účtu rozhodne analytik. |

## Pravidlo B: opakovaná neúspěšná přihlášení

| Pole | Volba | Proč |
|---|---|---|
| Práh v dotazu | 3 a více | Běžný překlep dělá 1, útok 4. V pravidle práh nastavit nejde, patří do KQL. |
| Frequency a lookback | Every hour, 4 hodiny | Pravidlo sčítá pokusy. Útok trval necelých 8 minut, do okna se vejde. |
| Alert title | `Opakovaná neúspěšná přihlášení: {{AccountName}} na {{DeviceName}}` | Účet a cíl na první pohled. |
| Severity | Medium | Samotné neúspěchy neznamenají průnik. |
| Tactic, Technique | Credential Access, T1110 Brute Force / T1110.001 Password Guessing | Jeden účet, několik hesel. Password Spraying (T1110.003) by znamenal mnoho účtů. |
| Impacted Assets | Device `DeviceId`, User `AccountSid` | `AccountSid` je silný identifikátor, má ho jen verze pro portál. |
| Related Evidence | IP `RemoteIP` | Zdroj pokusů, důležitý pro spojení s dalšími alerty. |
| Custom details | Zdroj = `RemoteDeviceName` | Ukáže na `zk-nb-07`. `FailedCount` ne: mezi běhy může růst a narušil by deduplikaci. |

| Akce | Volba | Co by na našich datech udělala |
|---|---|---|
| Isolate device | Ne | Odpojila by **souborový server**, protože `DeviceId` je cíl pokusů. Útočník sedí na `zk-nb-07`. |
| Disable user | Ne | Zastavila by účet `svc-zaloha`. Ten se na serveru hlásí jako služba (3. a 4. 11. v 01:00:05), takže by nejspíš přestalo fungovat zálohování. Rozhodnout má člověk. |

## Pravidlo C: průzkumné nástroje

| Pole | Volba | Proč |
|---|---|---|
| Frequency a lookback | Every hour, 4 hodiny | Tři nástroje je potřeba spočítat za okno. |
| Tactic, Techniques | Discovery, T1069.002 Domain Group a T1018 Remote System Discovery | `net group "Domain Admins"` zjišťuje členy skupiny, `nltest /dclist` řadiče domény. |
| Impacted Assets | Device `DeviceId`, User `AccountUpn` | Zařízení i účet, pod kterým nástroje běžely. |
| Automated actions | Collect investigation package | Stejné nástroje používá i správce, tvrdý zásah by byl předčasný. |

Pravidlo má **jednu taktiku**. Kdybys chtěl vyjádřit dvě, vytvoř dvě pravidla. Srovnání v dokumentaci navíc uvádí plný seznam technik jako *Planned*. Když techniku v nabídce nenajdeš, zvol nejbližší nadřazenou a přesnou zapiš do popisu.

## Před zapnutím

| Otázka | Odpověď |
|---|---|
| Co se stane hned po **Create**? | Pravidlo proběhne nad posledními 30 dny, vytvoří alerty i na staré události a spustí nastavené akce. |
| Kdy a podle čeho zapneš automatické akce? | Dotaz nejdřív spusť ručně nad 30 dny, potom ulož pravidlo bez izolace. Akci přidej, až projdeš **Triggered alerts** a falešné nálezy odstraníš. |
| Jak poznáš, že pravidlo běží v pořádku? | V seznamu **Custom detection rules** podle **Last run status** a **Next run**. Tabulka zdraví jako `SentinelHealth` pro custom detections není. |
