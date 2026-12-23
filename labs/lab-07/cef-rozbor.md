# Formulář: rozbor CEF řádku

Takhle mohl vypadat záznam na cestě z firewallu na log forwarder. Je to **jeden** řádek:

```text
<164>Nov  4 10:40:31 zk-fw01 CEF:0|Cvicny Vyrobce|ZK-Firewall|1.0|100|Traffic allowed|1|act=allow src=10.20.0.10 spt=32419 dst=203.0.113.145 dpt=443 proto=TCP app=ssl out=46310244 in=5120
```

Řádek je pro lab složený ze skutečného záznamu v `labs/data/CommonSecurityLog.csv`. Smyšlené doplňky, které v CSV nenajdeš: `<164>`, jméno `zk-fw01`, verze `1.0` a číslo typu události `100`.

## 1. Tři části řádku

Vypiš, kde která část začíná a končí.

| Část | Text |
|---|---|
| Hlavička Syslogu | |
| Hlavička CEF (pole oddělená `\|`) | |
| Rozšíření (dvojice klíč=hodnota) | |

## 2. Hlavička CEF

| Pořadí | Hodnota | Význam | Sloupec v `CommonSecurityLog` |
|---:|---|---|---|
| 1 | `CEF:0` | označení formátu a jeho verze | žádný |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |
| 7 | | | |

## 3. Rozšíření

Najdi v CSV řádek se stejnými hodnotami a podle něj urči sloupec.

| Klíč | Hodnota | Sloupec v `CommonSecurityLog` |
|---|---|---|
| `act` | | |
| `src` | | |
| `spt` | | |
| `dst` | | |
| `dpt` | | |
| `proto` | | |
| `app` | | |
| `out` | | |
| `in` | | |

## 4. Otázky

1. Z jakého času se plní `TimeGenerated` a proč se může lišit od času v hlavičce?
2. Firewall žádnou časovou zónu neposílá. Kdy to bude vadit?
3. Jakou závažnost má `LogSeverity` 1 a proč na ni nemůžeš spoléhat?
4. Co říká tenhle řádek obránci? Jedna věta.
5. Zpráva dorazila do `Syslog` i do `CommonSecurityLog`. Jak to napravíš? Uveď dvě možnosti.
