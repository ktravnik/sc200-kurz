# Lab 06: řešení návrhu automatizace

Pozor, tady je celé řešení.

## 1. Automation rules

Všechna mají trigger **When incident is created**.

| Order | Název | Podmínky | Akce | Expirace |
|---|---|---|---|---|
| 1 | Eskaluj | Severity Equals High **OR** Tactics Contains Defense Evasion **OR** Collection **OR** Command and Control | Change severity: High; Add tags: `eskalace` | Indefinite |
| 2 | Výjimka Berlín | účet Equals `michal.urban` **AND** IP Equals `192.0.2.88` **AND** Severity Equals Low **AND** Tag (Collection of all tags) Does not contain `eskalace` | Change status: Closed, důvod **Benign Positive – suspicious but expected**, komentář „Služební cesta Berlín, potvrdil vedoucí“ | 6. 11. 2026 23:59 |
| 3 | Úklid pro helpdesk | Alert product names Contains Defender for Endpoint **AND** Severity Equals Informational **AND** soubor Equals `lista-prohlizece.exe` | Assign owner: helpdesk; Add tags: `uklid` | Indefinite |
| 4 | Přiřaď SOC | Status Equals New **AND** Tag (Collection of all tags) Does not contain `uklid` | Assign owner: SOC | Indefinite |
| 5 | Spusť playbook pro napadený účet | Tag Contains `eskalace` **AND** (Tactics Contains Credential Access **OR** Defense Evasion **OR** Collection) | Run playbook: Napadený účet | Indefinite |

```mermaid
flowchart TD
    A["Vznikl incident"] --> B["1 Eskaluj<br/>High a tag eskalace"]
    B --> C["2 Výjimka Berlín<br/>zavře, jen když chybí tag eskalace"]
    C --> D["3 Úklid pro helpdesk<br/>vlastník a tag uklid"]
    D --> E["4 Přiřaď SOC<br/>jen nové bez tagu uklid"]
    E --> F["5 Spusť playbook<br/>jen eskalované účty"]
```

### Proč takhle

- **Eskalace první.** Jen tak výjimka pozná podle tagu, že incident obsahuje něco vážného, a nezavře ho. V opačném pořadí by se incident s Michalem a skutečným útokem nejdřív zavřel.
- **Výjimka před přiřazením.** Zavřený incident nemá stav New, takže ho pravidlo 4 nikomu nepřidělí.
- **Úklid před SOC.** Pravidlo 4 pozná tag `uklid` a nechá incident helpdesku.
- **Playbook poslední.** Čeká na odpověď člověka, takže poběží déle než 2 minuty. Automation rule mezitím pokračuje a nic za ním na jeho výsledek nespoléhá.
- **Různá čísla.** Se stejným číslem by o pořadí rozhodla náhoda a výjimka by mohla předběhnout eskalaci.

### Zkouška na alertech, které zbyly

Zjednodušení: každý alert má vlastní incident. Alerty z upravených pravidel mají taktiku Command and Control (F) a Credential Access (B, D).

| Alert | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| A Password Spray (High) | ano | – | – | ano | ano |
| E Inbox rule (Defense Evasion) | ano | – | – | ano | ano |
| J Mass download (Collection) | ano | – | – | ano | ano |
| H PowerShell, `lucie.horakova` (High) | ano | – | – | ano | – |
| I Custom network indicator (High) | ano | – | – | ano | – |
| F Threat intelligence, 2× (Command and Control) | ano | – | – | ano | – |
| B SSH (Medium) | – | – | – | ano | – |
| D `svc-zaloha` (Low) | – | – | – | ano | – |
| C Lišta prohlížeče | – | – | ano | – | – |
| L Michal v Berlíně | – | ano | – | – | – |
| K Not junk | – | – | – | – | – |

Alert K vznikne díky ladění už vyřešený, proto nemá stav New.

U D stojí za to zvýšit závažnost přímo v analytickém pravidle. Práh 10 už překlepy nepustí a za pokusy na `svc-zaloha` 4. 11. v 10:12:09 následovalo úspěšné přihlášení. S hodnotou High by incident prošel eskalací a spustil i playbook. Tam je lidské schválení důležité: zakázaný servisní účet může zastavit zálohy.

### Na co si dát pozor v ostrém provozu

- Přesné hodnoty taktik a entit si ověř ve výběru v průvodci. V tabulce `AlertInfo` jsou ve sloupci `Category` psané dohromady, třeba `DefenseEvasion`.
- V Defender portal běží pravidla i na incidentech z Defender XDR. Pro vlastní pravidla je spolehlivá podmínka **Analytic rule name**. Název incidentu nepoužívej.
- Incident se v Sentinelu může objevit až za 5 minut a pravidlo spustit až za 10 minut. Automatizace tedy není okamžitá.
- Když vážný alert přibude do incidentu později, create pravidla už se znovu nespustí. Na to je trigger **When incident is updated** s podmínkou Alerts **Added**. Má vlastní frontu a běží až po create pravidlech.

## 2. Playbook „Napadený účet“

```mermaid
flowchart TD
    A["Trigger:<br/>Microsoft Sentinel incident"] --> B["Entities - Get<br/>účty a IP adresy"]
    B --> C{"Je v incidentu účet?"}
    C -->|"ne"| D["Komentář do incidentu:<br/>účet chybí, řeší analytik"]
    D --> Z["Konec"]
    C -->|"ano"| E["Založ tiket"]
    E --> F["Zpráva SOC do Teams"]
    F --> G["E-mail správcům:<br/>Block / Ignore"]
    G --> H{"Co odpověděli?"}
    H -->|"Block"| I["Zakaž účet<br/>v Microsoft Entra ID"]
    I --> J{"Je IP v incidentu<br/>a není firemní?"}
    J -->|"ano"| K["Zablokuj IP<br/>na firewallu"]
    J -->|"ne"| L["Komentář do incidentu:<br/>co se provedlo"]
    K --> L
    L --> Z
    H -->|"Ignore"| M["Zavři incident<br/>a tiket"]
    M --> Z
    H -->|"nikdo do 30 minut"| N["Upozorni službu,<br/>incident nech otevřený"]
    N --> Z
```

Kostra (tiket, Teams, e-mail, Block, Ignore) je ze scénáře Microsoftu v lekci 13. Tři věci jsme přidali sami: kontrolu účtu, kontrolu firemní IP a časový limit. Těch 30 minut je naše volba, uprav ji podle firmy.

- **Kroky mimo Sentinel:** tiket, Teams, e-mail, Microsoft Entra ID, firewall. Kvůli nim nestačí automation rule.
- **Kde rozhoduje člověk:** před zákazem účtu a blokováním IP. Falešný poplach by jinak zastavil práci nevinnému.
- **Proč kontrola IP:** z `192.0.2.10` se hlásí celá kancelář. Její zablokování by odřízlo firmu, ne útočníka.
- **Proč po Block incident nezavíráme:** zákaz účtu útok zastaví, ale nevyšetří. Zbývá třeba pravidlo ve schránce Tomáše.
- **Proč komentář:** kdo incident otevře, hned vidí, co playbook udělal. K zápisu potřebuje **Incident ARM ID**, který incidentový trigger dodá.

## 3. Oprávnění

| Kdo | Co potřebuje udělat | Role |
|---|---|---|
| Servisní účet Sentinelu | spustit playbook z automation rule | **Microsoft Sentinel Automation Contributor** na resource group s playbookem |
| Identita playbooku (nejlépe managed identity) | zapsat komentář a změnit stav | **Microsoft Sentinel Responder** |
| Analytik | spustit playbook ručně | **Microsoft Sentinel Playbook Operator** |
| Ty | připojit playbook k automation rule | **Microsoft Sentinel Contributor** |

Je-li playbook v akci **Run playbook** šedý, chybí první řádek. Napravíš to přes **Manage playbook permissions**. Oprávnění pro Microsoft Entra ID, Teams a firewall se nastavují zvlášť v jejich připojeních.
