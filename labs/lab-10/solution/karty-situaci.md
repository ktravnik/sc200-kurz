# Karty situací: vzorové řešení

Pořadí je úsudek podle dat, ne předpis z dokumentace. Jiné pořadí je v pořádku, pokud ho obhájíš. Tři věci ale platí vždy: zadrž šíření, důkazy zajisti před nápravou a uvolňuj až nakonec.

| Karta | Pořadí akcí |
|---|---|
| A | ISO → KON → BAL → LR → AV → KON → UVO |
| B | ISO (po rychlé domluvě) → KON → BAL → LR → KON → UVO |
| C | NIC |
| D | NIC, případně AV |
| E | RES → AV → KON |
| F | CON → KON |
| G | KON → ISO → BAL → LR → UVO |

## Karta A: Lucie a faktura

- **ISO:** PowerShell spuštěný Wordem se připojuje na `203.0.113.145` a už proběhl průzkum domény. Hrozí šíření.
- **KON:** ověříš, že izolace opravdu proběhla. Odeslaný příkaz není výsledek.
- **BAL, potom LR:** balíček je snímek stavu, live response míří na konkrétní soubor. Obojí předtím, než něco smažeš. Mazání je až na konci [plánu](plan-live-response.md).
- **AV:** plný sken jako kontrola po nápravě.
- **UVO:** teprve když je faktura pryč, perzistence prověřená, sken čistý a Luciin účet zabezpečený (nové heslo, zrušené relace).

**RES** není chyba, ale izolaci nenahradí: síť neodpojí. Povoluje soubory podepsané certifikátem vydaným Microsoftem a útočník tu používal hlavně součásti Windows. Že by je omezení pustilo, je úsudek, v datech to nevidíš.

**Důkaz ceny čekání:** po 09:15 proběhlo ještě 8 spojení na řídicí server a druhý den RDP na souborový server.

Zařízení neizoluj a nenechávej být: ruční izolace sama skončí po 7 dnech.

## Karta B: Tichý server

- **ISO:** účet `svc-zaloha` sbalil firemní dokumenty do `C:\ProgramData\zal\zal.7z`. Pravděpodobný další krok je odeslání.
- **Komu zavolat:** správci serveru (v datech se na něj přes RDP běžně hlásí `ondrej.benes`) a vedoucímu směny. Řekni: „Izoluju souborový server, sdílené složky nepojedou. Vidím přípravu dat k odeslání.“
- **Kolik bylo času:** archiv vznikl v 10:32:05, spojení ven začalo v 10:40:30. Celkem 8 minut a 25 sekund, od 10:33 jen 7 a půl minuty. Kdo smí rozhodnout o odpojení serveru, si proto firma musí určit předem.
- **BAL a LR:** stejná logika jako u karty A. Live response pro servery má vlastní přepínač v **Advanced features**.
- **Souběžně:** zablokovat účet `svc-zaloha`. Izolace serveru účet nezastaví jinde.
- **UVO:** až po nápravě a kontrole, spolu se správcem.

Na co myslet: automatická izolace v rámci attack disruption funguje jen na uživatelských stanicích, takže server za tebe automatika neizoluje. Na high-value assets mohou být akce zašedlé. A izolace serveru s Hyper-V odřízne i všechny jeho virtuální počítače.

## Karta C: Kódovaný příkaz jinde

**NIC.** Na `zk-nb-05`, `zk-nb-11`, `zk-nb-14` a `zk-nb-16` spustil PowerShell nástroj `zk-sprava.exe --inventura` pod účtem `system`. U Lucie ho spustil Word pod jejím účtem.

Kolegovi odpovíš: „Přepínač není důkaz. Podívej se na rodiče. Ověřím u IT, že inventura běžela, a zapíšu to.“ Izolace by zbytečně zastavila čtyři lidi.

## Karta D: Zastavený program

**NIC.** Název alertu říká, že program byl zastaven, vážnost je Informational. V datech na `zk-nb-12` nevidíš žádné podezřelé procesy ani spojení na `203.0.113.145`. Pro jistotu můžeš spustit **AV** (quick). Izolace by Filipovi vzala síť bez důvodu.

## Karta E: Filip to zkouší znovu

- **RES:** poběží jen soubory podepsané certifikátem vydaným Microsoftem. Síť zůstane.
- **AV:** najde, co už se na notebook dostalo.
- **KON:** ověření výsledku.
- **Co uživatel pocítí:** přestanou mu fungovat i legitimní programy jiných výrobců. Zobrazí se mu upozornění.
- **Jak to vrátit:** **Remove app restrictions**, komentář, **Confirm**.

Předpoklady: Microsoft Defender Antivirus a Windows 10 1709+, Windows 11 nebo Windows Server 2019+.

## Karta F: Neznámá krabička

- **CON:** úložiště není onboardované, takže nemá, co by samo sebe odpojilo. Komunikaci s ním blokují **ostatní onboardovaná zařízení**. Projeví se to do 5 minut.
- **KON:** ověření výsledku.
- **Proč ne Isolate device:** ta je pro onboardovaná zařízení.
- **BAL ani LR** tu nejsou k dispozici. Zařízení najdi fyzicky a zjisti, čí je.

Zrušení: **Release from containment**.

## Karta G: Automatika byla rychlejší

1. **KON:** stav failed znamená, že izolace možná neplatí. Ověř, zda je notebook online.
2. **Tři místa:** incident (karta **Activities**), stránka zařízení (stav izolace), **Action center**.
3. **ISO:** když je notebook online a riziko trvá, akci zopakuj ručně. U ruční izolace offline zařízení zkouší Defender akci až 3 dny, potom ji musíš zadat znovu.
4. **BAL → LR:** automatika útok zadržuje, příčinu hledáš ty.
5. **UVO:** až po vyšetření a nápravě.

Uživateli odpovíš: „Rozumím, že to spěchá. Notebook je součástí incidentu. Domluvím náhradní zařízení a dám ti vědět, až bude čistý.“ Tlak uživatele není důvod k uvolnění.
