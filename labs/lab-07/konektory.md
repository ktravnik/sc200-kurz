# Formulář: konektor k 10 zdrojům

Zkopíruj si ho třeba jako `moje-konektory.md`. Zelená kancelář je smyšlená firma.

Konektory, ze kterých vybíráš (jeden přebývá a jeden zdroj hotový konektor nemá):

Windows Security Events via AMA · Windows Forwarded Events · Windows DNS Events via AMA · Syslog via AMA · Common Event Format (CEF) via AMA · Custom Logs via AMA · Microsoft Defender XDR · Azure Activity · Azure Key Vault · Threat intelligence - TAXII

| # | Zdroj a požadavek | Konektor nebo jiná cesta | Tabulka | Co nesmíš zapomenout |
|---:|---|---|---|---|
| 1 | Řadič domény `ZK-SRV-DC01`, fyzický server v kanceláři. Agent smí být nainstalovaný. Auditor chce přihlášení i odhlášení. | | | |
| 2 | Starý účetní server s Windows v doméně. Dodavatel zakázal instalovat agenty. | | | |
| 3 | Firewall `ZK-Firewall`. Agenta na něj nedáš, zprávy posílá ve formátu CEF. | | | |
| 4 | Linuxový server `zk-lnx-web01`: zprávy `sshd`, `cron` a `systemd` ze Syslogu. | | | |
| 5 | Tentýž server: přístupový log webu nginx, obyčejný textový soubor na disku. | | | |
| 6 | Incidenty, alerty a surové tabulky `Device*` z Defenderu. | | | |
| 7 | Kdo v Azure vytvořil nebo smazal prostředek. Týká se i subscriptions, které teprve vzniknou pod stejným scope. | | | |
| 8 | Kdo četl tajemství v Azure Key Vault. | | | |
| 9 | Oborový partner nabízí indikátory hrozeb na serveru TAXII 2.1. | | | |
| 10 | Vlastní objednávková aplikace umí poslat JSON přes REST. Na server agenta dát nechceš. | | | |

**Který konektor zbyl a pro jaký zdroj by se hodil?**

