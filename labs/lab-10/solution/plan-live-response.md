# Plán live response: vzorové řešení

Příkazy jsou jen z dokumentace. Cesty a jména pocházejí z cvičných dat. Pořadí je doporučení kurzu, dokumentace ho nepředepisuje.

## Před relací

- V **Advanced features** je zapnuté live response. Pro server i **live response pro servery**, protože má vlastní přepínač.
- Role dovoluje příkazy **advanced**. Pro kroky 1–6 by stačila basic.
- Investigation package je vyžádaný a stažený z **Action center**. Dělá se tlačítkem na stránce zařízení, příkaz `collect` je jen pro macOS a Linux.
- Zařízení je izolované. Spojení se službou Defender for Endpoint při izolaci zůstává. Když se relace neotevře, ověř, že je zařízení online a že jsou koncové body služby dostupné.

## Plán A: zk-nb-07

| Krok | Příkaz | Úroveň | Co hledám nebo čekám | Mění zařízení? |
|---:|---|---|---|---|
| 1 | `processes -name powershell.exe` | Basic | Běží ještě? 3. 11. měl PID 18662, dnes může být jiné. | ne |
| 2 | `connections -output json` | Basic | Spojení na `203.0.113.145`. Po izolaci tam být nemusí. | ne |
| 3 | `persistence` | Basic | Známé způsoby trvalého usazení. Doplň `startupfolders` a `services`. | ne |
| 4 | `scheduledtasks` | Basic | Úlohy, které nikdo z IT nezná | ne |
| 5 | `fileinfo "C:\Users\lucie.horakova\Downloads\faktura-2026-1187.docm"` | Basic | Existuje soubor a sedí s velikostí 48 213 bajtů z dat? | ne |
| 6 | `getfile "C:\Users\lucie.horakova\Downloads\faktura-2026-1187.docm"` | Basic | Kopie u mě. Porovnám SHA1 s `0661fd5e…1814`. Soubor neotevírám. | ne |
| 7 | `analyze file "C:\Users\lucie.horakova\Downloads\faktura-2026-1187.docm"` | Advanced | Verdikt k souboru | ne |
| 8 | `remediate file "C:\Users\lucie.horakova\Downloads\faktura-2026-1187.docm" -auto` | Advanced | Soubor se smaže. | **ano** |
| 9 | `remediate list` | Advanced | Faktura je v seznamu napravených entit. | ne |

**Hranice leží před krokem 8.** Dokud nemáš balíček a vzorek z kroku 6, dál nejdeš.

Když se faktura na místě nenajde, použij `findfile faktura-2026-1187.docm`. Omylem napravený soubor vrátíš přes `undo file "<cesta>"`.

**Proč ne `remediate process` na `powershell.exe`?** Podle dokumentace tento příkaz proces zastaví **a smaže jeho soubor**. Tady by to byl `C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`, tedy součást Windows, ne malware. Bezpečnější je nechat zařízení izolované a po sběru důkazů ho restartovat, nebo proces ukončit schváleným firemním skriptem z library přes `run`. Restart sám o sobě neodstraní perzistenci, proto kroky 3 a 4.

Najdeš-li v kroku 3 nebo 4 cizí položku, nejdřív ji zapiš a teprve pak naprav přes `remediate`. Cvičná data o perzistenci nic neříkají, takže předem netvrď, že tam je, ani že není.

## Plán B: zk-srv-file01

| Krok | Příkaz | Úroveň | Co hledám nebo čekám | Mění zařízení? |
|---:|---|---|---|---|
| 1 | `processes` | Basic | Běží ještě něco pod účtem `svc-zaloha`? Známá jména: `7z.exe`, `curl.exe`. | ne |
| 2 | `connections` | Basic | Spojení na `203.0.113.145` nebo na jiné neznámé adresy | ne |
| 3 | `dir "C:\ProgramData\zal"` | Basic | Šest dokumentů a `zal.7z`. Je tam něco, co v datech chybí? | ne |
| 4 | `fileinfo "C:\ProgramData\zal\zal.7z"` | Basic | Velikost 46 120 500 bajtů, údaje do spisu | ne |
| 5 | `getfile "C:\ProgramData\zal\zal.7z" &` | Basic | Důkaz, co mohlo odejít. Běží na pozadí, stav ukáže `jobs`, zpět ho vrátí `fg <ID příkazu>`. | ne |

Doplň `persistence`, `scheduledtasks` a `services`, stejně jako u notebooku.

Archiv nejspíš obsahuje mzdy a personální údaje. Stáhni ho jen se souhlasem odpovědné osoby a ulož ho do chráněného úložiště.

**Co zatím nesmažu:** celou složku `C:\ProgramData\zal`. Je to nejlepší důkaz o tom, které údaje mohly uniknout. A nikdy ne `7z.exe` ani `curl.exe`: jsou to nástroje, které útočník zneužil.

## Po relaci

- **Disconnect session > Confirm.**
- Během relace jsou příkazy na kartě **Command log**, později v **Action center > History**.
- `Ctrl + C` ruší příkaz jen v portálu. Na zařízení může běžet dál, a to i `remediate`.

## Limity

- nečinnost: 30 minut
- běžný příkaz: 10 minut
- `getfile`: 30 minut a 3 GB (archiv má asi 46 MB, vejde se)
- relací na jednom zařízení: 1
