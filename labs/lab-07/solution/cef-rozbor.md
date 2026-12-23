# Řešení: rozbor CEF řádku

## 1. Tři části

| Část | Text |
|---|---|
| Hlavička Syslogu | `<164>Nov  4 10:40:31 zk-fw01` |
| Hlavička CEF | `CEF:0\|Cvicny Vyrobce\|ZK-Firewall\|1.0\|100\|Traffic allowed\|1\|` |
| Rozšíření | `act=allow` až `in=5120` |

Číslo v `<164>` je priorita, ve které je zakódovaná facility a závažnost Syslogu. Stejné číslo má testovací zpráva v dokumentaci konektoru. Výpočet je facility × 8 + závažnost: 20 × 8 + 4, tedy `local4` a warning.

## 2. Hlavička CEF

| Pořadí | Hodnota | Význam | Sloupec |
|---:|---|---|---|
| 1 | `CEF:0` | formát a jeho verze | žádný |
| 2 | `Cvicny Vyrobce` | výrobce | `DeviceVendor` |
| 3 | `ZK-Firewall` | produkt | `DeviceProduct` |
| 4 | `1.0` | verze produktu | `DeviceVersion` |
| 5 | `100` | typ události | `DeviceEventClassID` |
| 6 | `Traffic allowed` | čitelný popis | `Activity` |
| 7 | `1` | závažnost | `LogSeverity` |

`DeviceVersion` a `DeviceEventClassID` ve skutečné tabulce jsou, cvičné CSV je ale neobsahuje.

## 3. Rozšíření

| Klíč | Hodnota | Sloupec |
|---|---|---|
| `act` | `allow` | `DeviceAction` |
| `src` | `10.20.0.10` | `SourceIP` |
| `spt` | `32419` | `SourcePort` |
| `dst` | `203.0.113.145` | `DestinationIP` |
| `dpt` | `443` | `DestinationPort` |
| `proto` | `TCP` | `Protocol` |
| `app` | `ssl` | `ApplicationProtocol` |
| `out` | `46310244` | `SentBytes` |
| `in` | `5120` | `ReceivedBytes` |

**Odkud to je:** hodnoty a sloupce ověříš v CSV u záznamu z 2026-11-04 10:40:31. Zkratky klíčů a výpočet priority jsou obecná znalost formátů CEF a Syslog, v podkladech kurzu popsané nejsou. U skutečného zařízení se řiď dokumentací výrobce.

## 4. Odpovědi

1. `TimeGenerated` je čas v UTC, kdy zprávu zpracoval **forwarder**. Čas z hlavičky Syslogu patří do `EventTime`. Liší se kvůli zpoždění a časovým zónám.
2. Když je forwarder v jiné zóně než firewall. Hlavička zónu nenese a čas se do UTC převádí podle zóny forwarderu.
3. 0 až 3 je Low. Závažnost určil firewall a pro něj je povolené spojení běžná věc. Že odešlo 46 MB na podezřelou adresu, z ní nepoznáš.
4. Souborový server `10.20.0.10` odeslal jedním spojením asi 46 MB na `203.0.113.145`, tedy na adresu, kterou najdeš i v `ThreatIntelIndicators`.
5. Možnosti:
   - na zařízeních odděl facility pro CEF a pro Syslog a v každé DCR vyber jen tu správnou,
   - do DCR pro Syslog přidej transformaci, která CEF odfiltruje:

```text
source
| where ProcessName !contains "CEF" and SyslogMessage !contains "CEF:0"
```

Kontrolují se oba sloupce, protože od AMA 1.41 nemusí `ProcessName` u nestandardních hlaviček „CEF“ spolehlivě obsahovat.
