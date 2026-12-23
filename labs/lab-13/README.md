# Lab 13: Skutečný Sentinel ve free trialu (volitelný)

*Navazuje na lekce 08 až 14. Poprvé nepracuješ s cvičnými daty, ale s ostrou službou. Proto je tu stejně důležité zapnutí, hlídání nákladů i úklid.*

> **Cíl:** Založíš workspace, zapneš Microsoft Sentinel, připojíš jeden bezplatný zdroj dat, zapneš jedno pravidlo a po zkoušení po sobě uklidíš.

**Pokryté cíle zkoušky**, doména *Manage a security operations environment* (40–45 %):

- *Specify Microsoft Sentinel roles* (L08)
- *Manage data retention for XDR and Microsoft Sentinel tables, including Analytics, Data lake, and XDR tiers* (L08, jen prohlídka)
- *Select data connectors based on data source requirements, including Windows logs and security events* (L09)
- *Configure collection of Azure activity logs by using Azure Policy and resource diagnostic settings* (L10)
- *Configure and manage analytics rules in Microsoft Sentinel SIEM* (L12, jedno scheduled pravidlo)
- *Create and configure automation rules in Microsoft Sentinel* (L13, nepovinné)
- *Create and configure Microsoft Sentinel workbooks* a *Optimize the Microsoft Sentinel platform* (L14)

Vlastní detekce z L11 tu nezkoušíš: v Sentinelu bez dalších služeb Defender jsou **Custom detection rules** omezené nebo nedostupné. Na ty je lab 05.

**Čas:** asi 90 minut práce, k tomu čekání na data, pár minut kontroly nákladů týdně a 20 minut na úklid.

## Máš to vůbec dělat?

Lab je navíc. Ke zkoušce ho nepotřebuješ a v osnově se vynechává jako první. Pusť se do něj, jen když platí všechno:

- ☐ máš náskok a hotové lekce 08 až 14
- ☐ máš předplatné Azure, nebo si ho chceš založit
- ☐ víš, že **Sentinel je placená služba** a trial má hranice
- ☐ máš v kalendáři místo na úklid

Jinak si projdi offline cestu.

### Co trial kryje a co ne

| Zdarma | Platí se i během trialu |
|---|---|
| prvních 10 GB denně v plánu Analytics, 31 dní na workspace | data nad 10 GB za den |
| ingest do Log Analytics i analýza Sentinelu do tohoto limitu | automatizace (například playbooky v Azure Logic Apps) |
| | Microsoft Sentinel data lake |
| | vlastní strojové učení (bring your own ML) |
| | ostatní služby Azure, například testovací VM |

Limit je 20 workspaces na tenant. Hranice 10 GB **nic nezastaví**, data nad ni se jen začnou účtovat.

## Co potřebuješ

- [checklist.md](checklist.md): kontrolní seznam. Zkopíruj si ho třeba jako `muj-checklist.md` a odškrtávej.
- **Online cesta:** předplatné Azure s rolí **Owner**. Samotné zapnutí zvládne **Contributor** na subscription, ale přiřazení Azure Policy v úkolu 3 chce **Owner**.
- **Offline cesta:** nic dalšího.

Použij vlastní testovací předplatné, ne firemní. A nepřipojuj cizí data.

### Offline cesta

1. Projdi [checklist.md](checklist.md) na papíře. Ke každému kroku napiš, **kde** v portálu ho uděláš a **která role** je potřeba.
2. Odpověz na kontrolní otázky v poslední části checklistu.
3. Porovnej s [solution/ocekavany-stav.md](solution/ocekavany-stav.md).
4. Chceš-li místo klikání trénovat dotazy, otevři `Hra-SC-200.html` a v ní pískoviště KQL. Cvičné tabulky už jsou nahrané.

### Online cesta

Tady je to jiné než v ostatních labech: pracuješ v **Azure portal** (https://portal.azure.com) a **Defender portal** (https://security.microsoft.com). Cluster `help` ani https://dataexplorer.azure.com/freecluster ti Sentinel nenahradí. Hodí se jen na trénink dotazů s bloky `let` z `labs/data/data.kql`, stejně jako v labech 01 až 12.

**Čas v dotazech:** cvičná data mají pevné datum 2.–5. 11. 2026, proto se v nich píše `between(datetime(...) .. datetime(...))`. Tvůj workspace ale plní **dnešní** data, takže tady je `ago()` správně.

## Krok za krokem

```mermaid
flowchart TD
    A["Úkol 1<br/>Budget a připomínka"] --> B["Úkol 2<br/>Workspace a Sentinel"]
    B --> C["Úkol 3<br/>Konektor Azure Activity"]
    C --> D["Úkol 4<br/>Pravidlo"]
    D --> E["Úkol 5<br/>Prohlídka"]
    E --> F["Úkol 6<br/>Kontrola nákladů<br/>každý týden"]
    F --> G["Úkol 7<br/>Úklid před koncem trialu"]
```

### Úkol 1: Pojistka před zapnutím (10 minut)

1. V Azure portal otevři **Cost Management + Billing > Cost Management** a vyber svoji subscription.
2. Vytvoř **budget** a upozornění. Částku zvol tak, aby tě upozornila včas.
3. Do kalendáře si dej dvě připomínky: týdenní kontrolu nákladů a **úklid nejpozději 28. den** od zapnutí. (28 je naše rezerva, trial trvá 31 dní.)

<details><summary>Nápověda: zastaví budget útratu?</summary>

Ne. Podle dokumentace budget sleduje náklady a upozornění dá vědět. Zastavit službu musíš ty.

</details>

### Úkol 2: Workspace a zapnutí Sentinelu (20 minut)

1. V Azure portal vyhledej **Microsoft Sentinel** a zvol **Create > Create a new workspace**.
2. U **Resource group** zvol **Create new**, například `rg-sc200-lab`. Celý lab patří do ní, díky tomu bude úklid přehledný.
3. Pojmenuj workspace, například `law-sc200-lab`, vyber region a dokonči **Review + Create > Create**.
4. Po nasazení znovu otevři **Microsoft Sentinel > Create**, vyber workspace a zvol **Add**.
5. **Zapiš si datum zapnutí** a datum konce trialu.
6. Otevři https://security.microsoft.com. První otevření chvíli trvá, tenant se teprve připravuje.
7. V **Settings > Microsoft Sentinel > Workspaces** zkontroluj, že tam workspace je.

<details><summary>Nápověda 1: workspace v Defender portal není</summary>

Automaticky se připojí workspace nového zákazníka, který má na subscription roli **Owner** nebo **User access administrator**. Jinak ho připoj podle stránky [Onboard Microsoft Sentinel to the Defender portal](https://learn.microsoft.com/en-us/azure/sentinel/microsoft-sentinel-onboard).

</details>

<details><summary>Nápověda 2: proč pořád ten Defender portal</summary>

Po 31. 3. 2027 nebude Sentinel v Azure portal podporovaný. Automaticky připojené workspaces se používají jen v Defender portal. Azure portal ti zůstane na založení workspace, náklady a úklid.

</details>

<details><summary>Nápověda 3: portál nabízí data lake</summary>

Odmítni. Data lake se platí i během trialu a sám ho nevypneš: offboarding jde jen přes support request.

</details>

### Úkol 3: Jeden bezplatný konektor (20 minut a čekání)

Připojíš **Azure Activity**: kdo co v Azure vytvořil, změnil nebo smazal. Ingest do tabulky `AzureActivity` se neúčtuje.

1. V **Content hub** najdi řešení **Azure Activity** a zvol **Install**.
2. V **Data connectors** otevři **Azure Activity > Open connector page**.
3. Zvol **Launch Azure Policy Assignment Wizard**.
4. **Basics:** jako **Scope** vyber svoji subscription.
5. **Parameters:** vyber svůj Log Analytics workspace.
6. **Remediation:** zaškrtni **Create a remediation task**. Bez něj se policy vztahuje jen na prostředky přidané později.
7. **Review + create > Create**.
8. Počkej. Potom v **Advanced hunting** spusť:

```kql online
AzureActivity
| summarize count() by CategoryValue
```

Prázdno hned po nastavení není chyba. Dokumentace u diagnostic settings počítá s prvními daty do 90 minut, vyhodnocení Policy běží jednou za 24 hodin.

<details><summary>Nápověda 1: kde to v menu je</summary>

Dokumentace uvádí víc cest. Content hub: **Microsoft Sentinel > Content management > Content hub**. Konektory: **Microsoft Sentinel > Configuration > Data connectors**, nebo **Setup & configuration > Data management > Data & connectors**.

</details>

<details><summary>Nápověda 2: data nejdou ani další den</summary>

1. Máš na scope roli **Owner**?
2. Vytvořil se remediation task?
3. Je v **Parameters** správný workspace?
4. Udělal jsi v Azure nějakou změnu? Activity log obvykle nezachycuje pouhé čtení. Stačí třeba vytvořit prázdnou resource group (a pak ji uklidit).
5. V **Azure Monitor > Activity log > Export Activity Logs** ověř, že vzniklo nastavení exportu. Když data nejdou ani po 24 hodinách, dokumentace radí nastavení vypnout a znovu zapnout.

</details>

### Úkol 4: Jedno pravidlo (10 minut)

1. V **Content hub** otevři řešení **Azure Activity** a vyber šablonu **Suspicious Resource deployment**.
2. Zvol **Create rule**. V průvodci nastav **Status** na **Enabled**, ostatní nech být.
3. Cestou si přečti kartu **Set rule logic** a do checklistu zapiš frekvenci, lookback a práh.
4. Na **Review and create** zvol **Create**.
5. Zkontroluj pravidlo v **Analytics** na kartě **Active rules**.

Incident vzniknout nemusí. Úkolem je mít zapnuté pravidlo a rozumět mu, ne vyrábět poplach.

**Nepovinné (L13):** vytvoř automation rule s triggerem **When incident is created**, podmínkou na toto pravidlo a akcí **Add tags**. Akci **Run playbook** nepoužívej, playbook běží v Azure Logic Apps a může stát peníze.

### Úkol 5: Prohlídka bez ukládání (20 minut)

| Kam | Co si zapsat | Lekce |
|---|---|---|
| **Access control (IAM)** na resource group | které role Sentinelu tu jdou přiřadit a kdo má jakou | L08 |
| **Tables** > `AzureActivity` > **Retention** | Analytics a Total retention; panel zavři **bez uložení** | L08 |
| stránka konektoru **Windows Security Events via AMA** | co chce v **Prerequisites** (nejdřív nainstaluj řešení **Windows Security Events**, DCR **nevytvářej**) | L09 |
| **MITRE ATT&CK** | kterou techniku pokrývá tvoje pravidlo | L12 |
| **Workbooks**, šablona **Workspace Usage Report** | kolik dat je volných a kolik účtovaných | L14 |
| **SOC optimization** | co doporučuje; přepočet je jednou za 24 hodin, v malém workspace může být skoro prázdno | L14 |

<details><summary>Nápověda: retence ukazuje jiné číslo, než čekáš</summary>

Ve workspace se Sentinelem je prvních 90 dní uložení zdarma. Výchozí nastavení ale může být 30 dní, zapiš si tedy, co opravdu vidíš.

</details>

### Úkol 6: Hlídání nákladů (5 minut týdně)

1. **Cost Management > Cost analysis**, zobrazení **Daily costs**. Přidej filtr **Service name** a vyber **Sentinel**, **Log Analytics** a **Azure Monitor**.
2. Podívej se jednou **i bez filtru**. VM nebo Logic App by ti jinak utekly.
3. V **Advanced hunting** se zeptej, které tabulky se účtují:

```kql online
Usage
| where StartTime >= startofday(ago(31d)) and EndTime < startofday(now())
| where IsBillable == true
| summarize BillableDataGB = sum(Quantity) / 1000. by bin(StartTime, 1d), DataType
```

Dotaz nezahrnuje dnešek. Když máš jen Azure Activity, je **prázdný výsledek dobrá zpráva**.

4. V **Settings > Pricing** ověř, že máš **pay-as-you-go**. Commitment tier začíná na 100 GB denně a dolů se z něj dá přejít až po 31 dnech.

<details><summary>Nápověda: jak poznám, že běží trial</summary>

V Azure portal ukazuje zbývající dny karta **News & guides > Free trial**. Pokud tě portál přesměruje do Defenderu, spolehni se na datum, které sis zapsal. Na vyúčtování má trial meter **Free trial Analysis**.

</details>

### Úkol 7: Úklid (20 minut)

**Odebrat Sentinel nestačí.** Log Analytics workspace po něm zůstane, a s ním i případné poplatky.

Postupuj podle části 7 v [checklist.md](checklist.md). Pořadí:

1. Zapiš si, co si chceš nechat (poznámky, snímky obrazovky). Smazání ber jako nevratné.
2. Vypni pravidlo a automation rule.
3. Zruš **přiřazení Azure Policy** a **export activity logu**. Nastavil jsi je na subscription, takže leží **mimo** tvoji resource group.
4. Projdi resource group a zkontroluj, že v ní není nic, co má zůstat.
5. Smaž workspace a všechno ostatní z labu, nejsnáz celou resource group.
6. Druhý den a pak ještě za týden zkontroluj **Cost analysis** bez filtru.
7. Budget zruš až nakonec.

> **Poctivě:** přesný postup mazání v podkladech kurzu není. Doložené je, že odebráním Sentinelu workspace nezmizí, a že poplatky workspace mohou běžet dál. Smazání celé resource group je běžný postup v Azure, ale před potvrzením si přečti, co ti portál vypíše.

<details><summary>Nápověda: co když chci pokračovat i po trialu</summary>

Můžeš. Od konce trialu ale platíš účtovaná data běžnou cenou. Nech jen bezplatné zdroje, budget i týdenní kontrolu. Bezplatné zůstávají například Azure Activity, `SentinelHealth` a bezpečnostní alerty. Surové logy Defenderu a Entra ID zpravidla ne.

</details>

## Oficiální laby Microsoftu

Chceš-li po základu pokračovat, jdi sem. Než začneš, přečti si u každého labu požadavky: vlastní VM, playbook nebo data lake znamenají náklady mimo trial.

- [Laby ke kurzu SC-200T00](https://microsoftlearning.github.io/SC-200T00A-Microsoft-Security-Operations-Analyst/) a jejich [repozitář](https://github.com/MicrosoftLearning/SC-200T00A-Microsoft-Security-Operations-Analyst)
- [Laby k Microsoft Sentinelu](https://microsoftlearning.github.io/configure-siem-security-operations-using-microsoft-sentinel/)
- [Microsoft Sentinel Training Lab](https://github.com/Azure/Azure-Sentinel/tree/master/Tools/Microsoft-Sentinel-Training-Lab) v repozitáři Azure-Sentinel
- Learn: [Configure your Microsoft Sentinel environment](https://learn.microsoft.com/en-us/training/paths/sc-200-configure-azure-sentinel-environment/) (3 h 45 min) a [Connect logs to Microsoft Sentinel](https://learn.microsoft.com/en-us/training/paths/sc-200-connect-logs-to-azure-sentinel/) (3 h 4 min)

Jednotlivé kroky těchto labů jsme neprocházeli. Obrazovky se můžou od návodů lišit, hlavně kvůli přesunu do Defender portal.

## Hotovo, když

**Offline:**

- ☐ u každého kroku checklistu víš, kde se dělá a kdo na něj má právo
- ☐ zodpověděl jsi kontrolní otázky a porovnal je s řešením

**Online navíc:**

- ☐ budget existoval **dřív** než workspace
- ☐ máš zapsané datum zapnutí i konce trialu
- ☐ `AzureActivity` vrací řádky a pravidlo je mezi **Active rules**
- ☐ data lake, playbook, commitment tier ani VM jsi nezapnul
- ☐ po úklidu nezůstal workspace, přiřazení policy ani export activity logu
- ☐ kontrola nákladů týden po úklidu neukazuje nic nového

Pak porovnej s [solution/ocekavany-stav.md](solution/ocekavany-stav.md).

## Zdroje

- [Onboard to Microsoft Sentinel](https://learn.microsoft.com/en-us/azure/sentinel/quickstart-onboard)
- [Plan costs and understand pricing and billing](https://learn.microsoft.com/en-us/azure/sentinel/billing) (trial, bezplatné zdroje, co zůstane po odebrání)
- [Manage and monitor costs](https://learn.microsoft.com/en-us/azure/sentinel/billing-monitor-costs)
- [Reduce costs](https://learn.microsoft.com/en-us/azure/sentinel/billing-reduce-costs)
- [Roles and permissions](https://learn.microsoft.com/en-us/azure/sentinel/roles)
- [Diagnostic settings-based connections](https://learn.microsoft.com/en-us/azure/sentinel/connect-services-diagnostic-setting-based) (Azure Activity přes Policy)
- [Activity log in Azure Monitor](https://learn.microsoft.com/en-us/azure/azure-monitor/fundamentals/activity-log)
- [Onboard to data lake and graph](https://learn.microsoft.com/en-us/azure/sentinel/datalake/sentinel-lake-onboarding) (proč ho nezapínat na zkoušku)
