# Checklist: Sentinel ve free trialu

Zkopíruj si soubor jako `muj-checklist.md`. Postup ke každé části je v [README.md](README.md).

Offline: místo odškrtnutí napiš, **kde** se krok dělá a **která role** ho smí provést.

Do souboru nepiš hesla ani klíče. Když ho budeš sdílet, vynech i ID subscription a tenantu.

## Moje údaje

| Co | Hodnota |
|---|---|
| Resource group | |
| Workspace | |
| Region | |
| Datum zapnutí Sentinelu | |
| Konec trialu (31 dní) | |
| Můj termín úklidu (nejpozději 28. den) | |
| Budget a hranice upozornění | |

## 1. Před zapnutím

- ☐ Vlastní testovací předplatné, ne firemní
- ☐ Role **Owner** na subscription ověřená
- ☐ Budget vytvořený
- ☐ Upozornění k budgetu nastavené na e-mail, který čtu
- ☐ Připomínka v kalendáři: týdenní kontrola nákladů
- ☐ Připomínka v kalendáři: úklid

## 2. Workspace a Sentinel

- ☐ Nová resource group jen pro tento lab
- ☐ Log Analytics workspace vytvořený
- ☐ Sentinel přidaný do workspace
- ☐ Datum zapnutí zapsané nahoře
- ☐ Workspace vidím v Defender portal
- ☐ Data lake jsem **nezapnul**

## 3. Konektor Azure Activity

- ☐ Řešení **Azure Activity** nainstalované z Content hub
- ☐ Policy přiřazená, scope: ______________________
- ☐ Remediation task vytvořený
- ☐ `AzureActivity` vrací řádky, první data přišla: ______________________
- ☐ Stav konektoru je **Connected**

## 4. Pravidlo

- ☐ **Suspicious Resource deployment** je mezi **Active rules**

| Nastavení | Hodnota v šabloně |
|---|---|
| Run query every | |
| Lookup data from the last | |
| Alert threshold | |
| Taktika a technika | |

- ☐ Nepovinné: automation rule s akcí **Add tags**, bez playbooku

## 5. Prohlídka

| Kde | Co jsem viděl |
|---|---|
| Role na resource group | |
| Retence `AzureActivity` (Analytics / Total) | |
| Předpoklady **Windows Security Events via AMA** | |
| MITRE ATT&CK | |
| Workspace Usage Report | |
| SOC optimization | |

## 6. Kontrola nákladů

- ☐ **Settings > Pricing** ukazuje pay-as-you-go

| Datum | Kolikátý den trialu | Náklady s filtrem | Náklady bez filtru | Účtované tabulky | V pořádku? |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |

**Kdy hned jednat:** objevila se služba, kterou neznám; tabulka, kterou jsem nepřipojil; nebo denní objem míří k 10 GB. Nejdřív zastavím zdroj, potom hledám příčinu.

## 7. Úklid

Uvnitř Sentinelu:

- ☐ Poznámky a snímky uložené mimo Azure
- ☐ Pravidlo a automation rule vypnuté

Mimo resource group, tady se nejčastěji zapomíná:

- ☐ Přiřazení Azure Policy pro Azure Activity zrušené
- ☐ Export activity logu zrušený (**Azure Monitor > Activity log > Export Activity Logs**)
- ☐ Testovací resource groups z úkolu 3 smazané

Resource group labu:

- ☐ Prošel jsem její obsah, nic z něj nechci
- ☐ Žádná VM, Logic App ani uložený workbook nezůstává jinde
- ☐ Workspace smazaný (odebrat jen Sentinel **nestačí**)
- ☐ Resource group smazaná

Po úklidu:

- ☐ Druhý den: Cost analysis bez filtru, výsledek: ______________________
- ☐ Za týden: Cost analysis bez filtru, výsledek: ______________________
- ☐ Budget a připomínky zrušené až teď

## 8. Kontrolní otázky

Odpověz z hlavy, jednou nebo dvěma větami.

1. Která role stačí na zapnutí Sentinelu a na čem ji potřebuješ? Která stačí na instalaci z Content hub?

   ______________________

2. Za den přiteče 12 GB do Analytics. Co se stane a co zaplatíš?

   ______________________

3. Jsi 10. den trialu a chceš vyzkoušet playbook a data lake. Je to zdarma?

   ______________________

4. Odebral jsi Sentinel z workspace. Je po nákladech?

   ______________________

5. Proč Azure Activity, a ne třeba přihlašovací logy z Entra ID?

   ______________________

6. Policy je přiřazená, ale existující subscription data neposílá. Na co jsi nejspíš zapomněl?

   ______________________

7. Kde budeš se Sentinelem pracovat po 31. 3. 2027?

   ______________________
