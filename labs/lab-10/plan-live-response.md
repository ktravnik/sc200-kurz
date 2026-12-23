# Plán live response

Zkopíruj si soubor třeba jako `muj-plan.md`. Piš **jen příkazy z tabulky dole**. Nic nikam nespouštíš, je to plán na papíře.

## Povolené příkazy (Windows)

| Úroveň | Příkazy |
|---|---|
| Basic | `cd`, `cls`, `connect`, `connections`, `dir`, `drivers`, `fg`, `fileinfo`, `findfile`, `getfile`, `help`, `jobs`, `persistence`, `processes`, `registry`, `scheduledtasks`, `services`, `startupfolders`, `status`, `trace` |
| Advanced | `analyze`, `library`, `putfile`, `remediate`, `run`, `undo` |

Na Windows **nejsou**: `collect`, `scan`, `isolate`, `release`. Obyčejné příkazy z příkazového řádku (`netstat`, `tasklist`, `del`, `copy`) v nabídce také nejsou.

## Před relací

- [ ] V **Advanced features** je zapnuté:
- [ ] Pro server navíc:
- [ ] Moje role dovoluje (basic, nebo advanced):
- [ ] Investigation package je vyžádaný a stažený:
- [ ] Zařízení je izolované:

## Plán A: zk-nb-07

| Krok | Příkaz | Úroveň | Co hledám nebo čekám | Mění zařízení? (ano/ne) |
|---:|---|---|---|---|
| 1 | | | běžící PowerShell | |
| 2 | | | spojení na `203.0.113.145` | |
| 3 | | | trvalé usazení útočníka | |
| 4 | | | naplánované úlohy | |
| 5 | | | údaje o faktuře | |
| 6 | | | vzorek faktury u mě | |
| 7 | | | verdikt k souboru | |
| 8 | | | odstranění faktury | |
| 9 | | | kontrola, co je napravené | |

**Hranice mezi čtením a změnou leží před krokem číslo:**

**Co udělám s běžícím `powershell.exe` a proč na něj nepoužiju `remediate process`:**

## Plán B: zk-srv-file01

| Krok | Příkaz | Úroveň | Co hledám nebo čekám | Mění zařízení? (ano/ne) |
|---:|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

**Co na serveru zatím nesmažu a proč:**

## Po relaci

- Jak relaci ukončím:
- Kde později dohledám použité příkazy:

## Limity, které se plánu týkají

- Nečinnost ukončí relaci po:
- Běžný příkaz smí běžet nejdéle:
- `getfile` smí běžet nejdéle a stáhne nejvýš:
- Souběžných relací na jednom zařízení:
