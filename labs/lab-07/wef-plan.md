# Formulář: plán Windows Event Forwarding

## Zadání

- 16 notebooků `ZK-NB-01` až `ZK-NB-16` v doméně. AMA na ně dávat nechceš, ale jejich Security log potřebuješ v Sentinelu.
- Kolektorem bude nový server `ZK-SRV-WEC01`, fyzický stroj v kanceláři.
- Notebook `ZK-NB-07` je podezřelý. Chceš z něj víc podrobností, i ty, které už v logu leží.
- Nový notebook má začít posílat události bez ruční práce na kolektoru.

Smyšlená čísla pro výpočty: notebook vytvoří průměrně 5 událostí/s, jeho Security log roste o 2 MB za hodinu a má maximální velikost 128 MB.

## 1. Cesta události

Doplň: notebook → ______ → ______ → tabulka ______

Kde poběží AMA? Kde bude Azure Arc?

## 2. Rozhodnutí

| Rozhodnutí | Baseline subscription | Targeted subscription |
|---|---|---|
| Které stroje | | |
| Source initiated, nebo collector initiated | | |
| Komu dáš přístup | | |
| „Read existing events“ | | |
| Doručování (Normal / Minimize Bandwidth / Minimize Latency) | | |
| Které události | | |

## 3. Příprava klientů přes GPO

Tři věci, bez kterých klient nic nepošle:

1.
2.
3.

A jedna věc, kterou WEF neudělá za tebe:

## 4. Výpočty

1. Kolik událostí za sekundu pošle 16 notebooků? Unese to jeden WEC?
2. Jak dlouho může být notebook mimo síť, než začne přepisovat neodeslané události?
3. Jak velký log potřebuje, aby přežil týden dovolené (168 hodin)?
4. Firma vyroste na 1 000 počítačů. Kolik kolektorů potřebuješ kvůli výkonu? A kolik, když má mít každý ještě záložní dvojče?

## 5. XML pro Baseline

Doplň `___`:

```xml
<QueryList>
  <Query Id="0" Path="Security">
    <!-- Neúspěšná přihlášení -->
    <Select Path="___">*[System[(___)]]</Select>
  </Query>
  <Query Id="1" Path="Security">
    <!-- Vymazaný Security log -->
    <Select Path="Security">___</Select>
  </Query>
</QueryList>
```

## 6. Kontrola a rizika

- Podle čeho poznáš, že události dorazily?
- Kde budeš hledat chybu na klientovi?
- Které vestavěné pravidlo přestane platit a proč?
