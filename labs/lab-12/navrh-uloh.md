# Návrh summary rule a KQL jobu

Vyplň prázdná pole. Do sloupce „Proč“ napiš důvod opřený o data nebo o limit nástroje.

## Část A: Summary rule nad firewallem

Otázka, na kterou má tabulka odpovídat: *Kdo kam posílá kolik dat?*

| Pole průvodce | Tvoje volba | Proč |
|---|---|---|
| Name | | |
| Destination table (nová: jméno a přípona) | | |
| Dotaz (Set summary logic) | | |
| Frekvence (20 minut až 24 hodin) | | |
| Zpoždění v minutách | | |
| SummaryLogs zapnout? | | |

Otázky:

1. Potřebuje dotaz v pravidle filtr času? Proč?
2. Které sloupce souhrn zahodí a na co se kvůli tomu už nezeptáš?
3. Jakou roli potřebuješ?
4. Co změníš, když se dotaz přiblíží limitu 10 minut?

## Část B: KQL job nad historií přihlášení

Otázka, na kterou má tabulka odpovídat: *Ze kterých zemí se každý člověk obvykle hlásí?*

| Pole průvodce | Tvoje volba | Proč |
|---|---|---|
| Název jobu (bez `#` a `-`) | | |
| Cílová vrstva | | |
| Tabulka: jaké jméno opravdu vznikne | | |
| Zdrojová tabulka a období | | |
| Konec časového okna | | |
| One time, nebo Scheduled | | |

Otázky:

1. Proč na tohle nestačí summary rule?
2. Proč ukládáš první a poslední výskyt do vlastních sloupců?
3. Co se stane, když job překročí hodinu?
4. Co se stane, když uložený jednorázový job upravíš?

## Rozhodni sám

Vyber nástroj: hunting query, KQL job, summary rule, search job, nebo notebook.

| Situace | Nástroj | Proč |
|---|---|---|
| Rychle ověřit nápad na datech z posledních dvou dnů | | |
| Každou hodinu součty z firewallu pro přehled | | |
| Za půl roku spojit přihlášení s událostmi Office | | |
| Najít jednu IP adresu v obřím archivu jedné tabulky, starším než onboarding do data lake | | |
| Obohatit nález, vykreslit ho a postup předat kolegovi | | |
