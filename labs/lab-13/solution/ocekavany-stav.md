# Lab 13: Očekávaný stav

Tenhle lab nemá jeden správný výstup ani řešení v KQL: každý workspace obsahuje jiná data. Porovnej si stav po jednotlivých úkolech. Popis vychází z dokumentace, v živém tenantu jsme ho nespouštěli, takže názvy v menu se můžou mírně lišit.

## Stav po jednotlivých úkolech

### Po úkolu 1: pojistka

| Co | Očekávaný stav |
|---|---|
| Budget | Existuje na subscription a má aspoň jedno upozornění |
| Kalendář | Týdenní kontrola a úklid nejpozději 28. den |

Budget na celé subscription je lepší než jen na resource group. Zachytí i to, co omylem vytvoříš jinde.

### Po úkolu 2: workspace a Sentinel

| Co | Očekávaný stav |
|---|---|
| Resource group | Nová, jen pro lab |
| Workspace | Jeden, se zapnutým Sentinelem |
| Defender portal | V menu je **Microsoft Sentinel**, workspace je v **Settings > Microsoft Sentinel > Workspaces** |
| Data lake | **Nezapnutý** |

**Příklad výpočtu:** zapnuto 1. 2. 2027. Když první den počítáš jako den 1, je den 28 neděle 28. 2. a den 31 středa 3. 3. 2027. Portál může konec ukázat o den jinak, rozhoduje portál.

**Častá chyba:** použít existující resource group. Workspace se Sentinelem už do jiné resource group ani subscription nepřesuneš a úklid bude nepřehledný.

### Po úkolu 3: konektor

| Co | Očekávaný stav |
|---|---|
| Content hub | **Azure Activity** je nainstalované |
| Azure Policy | Přiřazení na tvojí subscription, k němu remediation task |
| Konektor | **Connected**; platí, jen když data přišla v posledních 14 dnech |
| `AzureActivity` | Několik řádků podle toho, co jsi v Azure dělal |

V souhrnu podle `CategoryValue` čekej hlavně kategorii `Administrative`, protože jsi vytvářel a měnil prostředky. Další kategorie se objevit můžou, ale nemusí.

### Po úkolu 4: pravidlo

| Co | Očekávaný stav |
|---|---|
| **Active rules** | **Suspicious Resource deployment**, stav **Enabled** |
| Šablona | V **Rule templates** má značku `In use` |
| Incidenty | Klidně nula |
| Automation rule (nepovinné) | Jedna, akce **Add tags**, žádné **Run playbook** |

Frekvenci, lookback, práh a techniku opiš z průvodce. Schválně je tu neuvádíme: podklady kurzu je neobsahují a šablona se může změnit. Zkontroluj aspoň pravidlo z lekce 12: interval nesmí být delší než lookback.

### Po úkolu 5: prohlídka

| Kde | Co čekat |
|---|---|
| Role | Mimo jiné **Microsoft Sentinel Reader**, **Responder**, **Contributor**, **Playbook Operator** a **Automation Contributor** |
| Retence | Zapsané skutečné hodnoty, nic uloženého. Prvních 90 dní je zdarma. |
| **Windows Security Events via AMA** | Stroj mimo Azure potřebuje předem Azure Arc. Žádnou DCR jsi nevytvořil. |
| MITRE ATT&CK | Technika tvého pravidla má v matici aspoň jednu aktivní detekci, pokud ji šablona uvádí |
| Workspace Usage Report | Azure Activity patří mezi volná data |
| SOC optimization | Málo doporučení nebo žádné. Doporučení k využití dat hodnotí jen účtované tabulky za posledních 30 dní. |

### Během trialu: náklady

| Co | Očekávaný stav |
|---|---|
| **Settings > Pricing** | Pay-as-you-go jako **Current tier** |
| Účtované tabulky | Žádné, nebo jen zanedbatelný objem |
| Cost analysis bez filtru | Žádná služba, kterou neznáš |

| Co vidíš | Co to znamená | Co udělat |
|---|---|---|
| **Logic Apps** | Vytvořil jsi playbook | Vypnout a smazat |
| **Virtual Machines** nebo disky | Zůstal testovací stroj | Smazat i s prostředky kolem něj |
| Účtovaná tabulka v `Usage` | Připojil jsi placený zdroj; trial ho kryje jen do 10 GB denně | Potřebuješ ho? Jinak odpojit |
| Meter data lake | Workspace je v data lake | Sám ho nevypneš, je potřeba support request |
| **Free trial Analysis** | Bezplatný objem v rámci trialu | Nic, to je v pořádku |

### Po úkolu 7: úklid

| Co | Očekávaný stav |
|---|---|
| Resource group labu | Neexistuje |
| Log Analytics workspace | Neexistuje |
| Přiřazení Azure Policy | Na subscription už není |
| Export activity logu | Na subscription už není žádné nastavení mířící do smazaného workspace |
| Cost analysis | Po dni úklidu nepřibývají nové náklady labu. Starší dny v grafu zůstanou. |
| Budget | Zrušený jako poslední, až po týdenní kontrole |

**Proč zvlášť policy a export:** smazání resource group odstraní, co leží v ní. Přiřazení na subscription do ní nepatří.

Přesné kroky mazání podklady kurzu neobsahují. Doložené je, že odebrání Sentinelu workspace neodstraní.

## Odpovědi na kontrolní otázky

1. **Role.** Zapnutí: **Contributor** na subscription. Instalace z Content hub: **Microsoft Sentinel Contributor** na resource group s workspace. Jen na prohlížení stačí **Microsoft Sentinel Reader**.
2. **12 GB za den.** Sběr běží dál. Prvních 10 GB kryje trial, zbylé 2 GB se účtují. Limit je na každý den zvlášť.
3. **Playbook a data lake.** Zdarma nejsou, automatizace i data lake se účtují také během trialu. Data lake navíc sám nevypneš.
4. **Odebraný Sentinel.** Ne nutně. Log Analytics workspace zůstává a může mít vlastní poplatky. Smaž i ten a zkontroluj zbytek subscription.
5. **Proč Azure Activity.** Její ingest je zdarma a data si vyrobíš sám běžnou prací v Azure. Surové logy Entra ID se účtují. Během trialu by se do 10 GB denně vešly, po něm už ne.
6. **Chybějící data.** Na **remediation task**. Policy se sama vztahuje na prostředky přidané později. Pokud existuje, ověř roli **Owner** a správný workspace v **Parameters**.
7. **Po 31. 3. 2027.** Jen v **Defender portal** (https://security.microsoft.com).

## Co si z labu odnést ke zkoušce

- **Zapnout × používat:** Contributor na subscription × role Sentinelu na resource group.
- **Řešení × konektor:** nejdřív se z Content hub instaluje celé řešení, teprve potom se nastaví konektor.
- **Activity log × resource logs:** první se sbírá sám, druhé až po vytvoření diagnostic setting. Do workspace ale musíš poslat obojí.
- **Policy × remediation:** nové prostředky × ty, které už existují.
- **`SentinelHealth` × `SentinelAudit`:** neúčtovaná × účtovaná.
- **Pay-as-you-go × commitment tier:** podle skutečného objemu × závazek od 100 GB denně.

## Zdroje

- [Onboard to Microsoft Sentinel](https://learn.microsoft.com/en-us/azure/sentinel/quickstart-onboard)
- [Plan costs and understand pricing and billing](https://learn.microsoft.com/en-us/azure/sentinel/billing)
- [Manage and monitor costs](https://learn.microsoft.com/en-us/azure/sentinel/billing-monitor-costs)
- [Diagnostic settings-based connections](https://learn.microsoft.com/en-us/azure/sentinel/connect-services-diagnostic-setting-based)
- [Onboard to data lake and graph](https://learn.microsoft.com/en-us/azure/sentinel/datalake/sentinel-lake-onboarding)
