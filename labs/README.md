# Laby ke kurzu SC-200

Třináct cvičení, ve kterých si vyzkoušíš, co jsi četl v lekcích: píšeš dotazy v KQL, navrhuješ pravidla, třídíš incidenty a rozhoduješ, co udělat. Laby 01 až 12 zvládneš zdarma a offline. Lab 13 je volitelný a jako jediný pracuje se skutečným Sentinelem.

## Příběh

Pracuješ v bezpečnostním týmu smyšlené firmy **Zelená kancelář s.r.o.** Máš logy ze čtyř dnů, od 2. do 5. listopadu 2026: poštu, přihlášení, počítače, servery i firewall. Většina řádků je běžný provoz. Mezi nimi se ale skrývá něco, co tam nepatří, a pár stop, které jen vypadají podezřele. Každý lab ti ukáže jiný kus. Celek si složíš sám.

Firma, lidé, domény i adresy jsou vymyšlené a data neobsahují žádný škodlivý kód. Tabulky popisuje [data/README.md](data/README.md).

> **Neotvírej předem** soubor `data/SOLUTION-pribeh.md`. Je v něm celé rozuzlení.

## Přehled labů

| Lab | Téma | Lekce | Čas | Den |
|---|---|---|---|---|
| [01](lab-01/README.md) | KQL základy | L02 | 60 min | 30. 12. |
| [02](lab-02/README.md) | KQL join, let a parsování | L03 | 75 min | 30. 12. |
| [03](lab-03/README.md) | Phishing: od e-mailu k zařízení | L04, L17 | 90 min, bonusy 15 min | 30. 12., návrat 11. 1. |
| [04](lab-04/README.md) | Password spray jako analytické pravidlo | L12 | 90 min | 7. 1. |
| [05](lab-05/README.md) | Vlastní detekční pravidlo a MITRE ATT&CK | L11, L12 | 100 min | 6. 1., část MITRE 7. 1. |
| [06](lab-06/README.md) | Ladění šumu a automatizace | L05, L13 | 90 min | 8. 1. |
| [07](lab-07/README.md) | Sběr dat a DCR | L09, L10 | 110 min | 6. 1. |
| [08](lab-08/README.md) | Retence a náklady | L08 | 75 min | 6. 1. (nebo už 2. 1.) |
| [09](lab-09/README.md) | Triage incidentu | L15 | 100 min | 9. 1. |
| [10](lab-10/README.md) | Zásah na zařízení | L16 | 100 min | 10. 1. |
| [11](lab-11/README.md) | Stopy v Microsoft 365 | L20 | 80 min | 15. 1. |
| [12](lab-12/README.md) | Lov a hypotézy | L21, L22 | 2 h | 17. 1. |
| [13](lab-13/README.md) | Skutečný Sentinel ve free trialu (volitelný) | L08–L14 | 90 min a 20 min úklid, k tomu čekání na data | jen když máš náskok |

Časy jsou odhady. Když nestíháš, vynech nejdřív lab 13, potom 08 a nakonec 11.

## Jak na jeden lab

1. Přečti si lekci a pak `README.md` v dané složce.
2. Zkopíruj si startovní soubory (třeba `ukoly.kql` nebo formuláře `.md`) a piš do kopií. Otevřeš je v libovolném textovém editoru.
3. Než dotaz spustíš, odhadni, co vyjde.
4. Když se zasekneš, rozbal nápovědu. Řešení až potom.

### Offline (doporučené)

Otevři `Hra-SC-200.html` v kořeni kurzu a v menu zvol **KQL**. Tabulky už jsou v pískovišti nahrané, internet ani účet nepotřebuješ. Pískoviště umí jen část jazyka KQL. Když nějakou funkci nezná, napíše ti to.

### Online (Azure Data Explorer, zdarma)

1. Otevři https://dataexplorer.azure.com/freecluster a přihlas se účtem Microsoft.
2. Ze souboru [data/data.kql](data/data.kql) zkopíruj blok `let` každé tabulky, kterou dotaz používá. Končí řádkem `];`.
3. Hned pod něj vlož dotaz, **bez prázdného řádku** mezi nimi. Vše označ a spusť.

Data mají pevné datum, proto v dotazech piš `between (datetime(2026-11-02) .. datetime(2026-11-06))`, ne `ago()`.

Notebook `lov.ipynb` v labu 12 potřebuje Python 3 a VS Code nebo Jupyter.

## Jak používat `solution/`

- Otevři ji **až po vlastním pokusu**, klidně neúplném.
- Nejdřív porovnej řádek **Očekávaný výsledek**. Když sedí a dotaz máš napsaný jinak, je to v pořádku.
- Když nesedí, najdi první krok, kde se rozcházíte, a zapiš si proč.
- U návrhů a pořadí kroků bývá víc správných odpovědí. Důležité je, jestli svou volbu obhájíš.
- Bloky označené `kql online` pískoviště nespustí. Text u nich říká, kam patří.
- Řešení pozdějších labů prozrazují příběh, neotvírej je dopředu.

**Co je ověřené:** ostatní dotazy v řešeních proběhly v offline enginu a výsledky souhlasí. V Azure Data Exploreru, v živém portálu ani ve skutečném Sentinelu jsme laby nezkoušeli.
