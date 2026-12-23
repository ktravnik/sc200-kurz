# Návrh automatizace

Zkopíruj si soubor třeba jako `muj-navrh.md`.

## 1. Automation rules

Pravidla jsou schválně zamíchaná. Doplň **Order** (1 až 5), podmínky a akce.

| Order | Název | Trigger | Podmínky | Akce | Expirace |
|---|---|---|---|---|---|
| | Přiřaď SOC | When incident is created | | | |
| | Spusť playbook pro napadený účet | When incident is created | | | |
| | Výjimka Berlín | When incident is created | | | |
| | Eskaluj | When incident is created | | | |
| | Úklid pro helpdesk | When incident is created | | | |

- **Proč je první zrovna tohle pravidlo:**
- **Proč je poslední zrovna tohle pravidlo:**
- **Co by se stalo, kdyby dvě pravidla měla stejné číslo:**

## 2. Tok playbooku „Napadený účet“

Nahraď otazníky a přidej chybějící kroky.

```mermaid
flowchart TD
    A["Trigger: ?"] --> B["Zjisti z incidentu<br/>účet a IP adresu"]
    B --> C{"?"}
    C -->|"ne"| D["?"]
    C -->|"ano"| E["Založ tiket"]
    E --> F["?"]
    F --> G["E-mail správcům:<br/>Block / Ignore"]
    G --> H{"Co odpověděli?"}
    H -->|"Block"| I["?"]
    H -->|"Ignore"| J["?"]
```

- **Které kroky mění něco mimo Sentinel:**
- **Kde rozhoduje člověk a proč:**
- **Co když nikdo neodpoví:**

## 3. Oprávnění

| Kdo | Co potřebuje udělat | Role |
|---|---|---|
| Servisní účet Sentinelu | spustit playbook z automation rule | |
| Identita playbooku | zapsat do incidentu komentář a změnit stav | |
| Analytik | spustit playbook ručně | |
| Ty | připojit playbook k automation rule | |
