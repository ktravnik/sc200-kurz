# Řešení: konektor k 10 zdrojům

| # | Zdroj | Konektor nebo cesta | Tabulka | Nezapomeň |
|---:|---|---|---|---|
| 1 | `ZK-SRV-DC01` | **Windows Security Events via AMA** | `SecurityEvent` | Fyzický server potřebuje Azure Arc **před** zapnutím konektoru. Odhlášení 4634 je v sadě Common, v Minimal chybí. |
| 2 | Starý účetní server | **Windows Forwarded Events** | `WindowsEvent` | Server přeposílá přes WEF na kolektor (WEC). AMA, a mimo Azure i Arc, patří na WEC. |
| 3 | `ZK-Firewall` | **Common Event Format (CEF) via AMA** | `CommonSecurityLog` | Linuxový log forwarder s AMA a na něm instalační skript, který otevře port 514. Forwarder mimo Azure potřebuje Arc. |
| 4 | Syslog z `zk-lnx-web01` | **Syslog via AMA** | `Syslog` | AMA běží přímo na zdroji, forwarder není potřeba. Vyber facility a minimální úroveň. |
| 5 | Log nginx v souboru | **Custom Logs via AMA** (Preview) | `NGINX_CL` | Cesta k souboru se zadává v poli **File pattern**. Předvyplněné pole **Transform** neupravuj. |
| 6 | Defender | **Microsoft Defender XDR** | `SecurityIncident`, `SecurityAlert`, `Device*` | Po připojení Sentinelu do Defender portálu se zapne sám. Tabulky `DeviceTvm*` se do Sentinelu neukládají. |
| 7 | Změny v Azure | **Azure Activity** | `AzureActivity` | Přiřazení přes Azure Policy vyžaduje roli Owner na scope. Pro existující prostředky zaškrtni **Create a remediation task**. |
| 8 | Čtení z Key Vault | **Azure Key Vault** | `AzureDiagnostics` | Jde o resource logs. Bez diagnostic setting se nesbírá nic. |
| 9 | Partner s TAXII | **Threat intelligence - TAXII** | `ThreatIntelIndicators` | Potřebuješ API root URL a Collection ID. Ostatní STIX objekty jdou do `ThreatIntelObjects`. |
| 10 | Vlastní aplikace | **Logs Ingestion API**, žádný konektor | vlastní tabulka `…_CL` | Tabulka musí existovat předem. Identita aplikace potřebuje na DCR roli Monitoring Metrics Publisher. |

**Zbyl Windows DNS Events via AMA.** Hodil by se pro servery DNS s Windows a plní `ASimDnsActivityLogs`.

## Kde se nejčastěji chybuje

- **1 a 2:** oba stroje mají stejný Security log, ale jinou tabulku. Vestavěné pravidlo nad `SecurityEvent` účetní server neuvidí.
- **3 a 4:** oba posílají Syslog. Rozhoduje formát zprávy, ne způsob dopravy.
- **4 a 5:** jeden server, dva konektory. Na jeden stroj můžeš navázat víc DCR.
- **7 a 8:** control plane proti data plane. Čtení tajemství v activity logu nehledej.
- **9:** katalog konektorů u TAXII stále uvádí starou tabulku `ThreatIntelligenceIndicator`. Článek o threat intelligence píše, že příjem do ní měl skončit 31. 7. 2025 a indikátory jsou v `ThreatIntelIndicators`.
- **10:** HTTP Data Collector API není podporované po 14. 9. 2026.

Podklady: `research/research.md`, lekce 09 a 10; tabulky u nginx, Key Vault a TAXII navíc `research/docs/09/azure__sentinel__data-connectors-reference.md`.
