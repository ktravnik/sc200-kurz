# Řešení: plán Windows Event Forwarding

## 1. Cesta události

notebook → `ZK-SRV-WEC01` (WEC) → AMA na stejném serveru → tabulka `WindowsEvent`

AMA i Azure Arc patří jen na `ZK-SRV-WEC01`. Je to fyzický server, Arc proto musí být první. Notebooky kvůli WEF nepotřebují ani jedno.

## 2. Rozhodnutí

| Rozhodnutí | Baseline subscription | Targeted subscription |
|---|---|---|
| Které stroje | všech 16 notebooků | jen `ZK-NB-07` |
| Kdo začíná | source initiated | source initiated; collector initiated je tu také obhajitelné, jde o jeden stroj |
| Přístup | ACL pro skupinu s **účty počítačů**, do které patří všechny notebooky | ACL pro skupinu, ve které je jen účet počítače `ZK-NB-07` |
| „Read existing events“ | ne, stačí nové události | **ano**, jinak starší události nedostaneš |
| Doručování | Normal, čekání nejvýš 15 minut | Minimize Latency, nejvýš 30 sekund |
| Události | neúspěšná přihlášení, vymazaný log, spuštění procesů, správa účtů | navíc síťová přihlášení, DNS dotazy, PowerShell, ukončení procesů |

Minimize Bandwidth by mohl čekat až 6 hodin, to je na vyšetřování pozdě. Baseline s Minimize Latency je také v pořádku.

Collector initiated by u Baseline porušil zadání: každý nový notebook bys musel dopsat do seznamu na kolektoru.

## 3. Příprava klientů přes GPO

1. adresa (URI) kolektoru
2. spuštěná služba **WinRM**
3. účet **Network Service** ve skupině **Event Log Readers**

Za tebe WEF nezařídí **audit policy**. Co se do logu nezapíše, to se nepřepošle. Totéž platí pro velikost logu a zapnutí zakázaných kanálů.

## 4. Výpočty

1. 16 × 5 = **80 událostí/s**. Orientační hranice je 3 000 událostí/s, jeden WEC stačí.
2. 128 ÷ 2 = **64 hodin**. To je právě víkend od pátku 16:00 do pondělí 8:00, bez rezervy.
3. 168 × 2 = **336 MB**, v praxi s rezervou víc. O přepsaných událostech se kolektor nedozví.
4. 1 000 × 5 = 5 000 událostí/s, 5 000 ÷ 3 000 ≈ 1,7, tedy **2 kolektory** a počítače mezi ně rozdělené. Se záložními dvojčaty **4**. Záložní WEC dostává stejné události, výkon nepřidá.

Kapacitu pomůže zvýšit úspornější formát:

```text
wecutil ss "NazevSubscription" /cf:Events
```

## 5. XML pro Baseline

```xml
<QueryList>
  <Query Id="0" Path="Security">
    <!-- Neúspěšná přihlášení -->
    <Select Path="Security">*[System[(EventID=4625)]]</Select>
  </Query>
  <Query Id="1" Path="Security">
    <!-- Vymazaný Security log -->
    <Select Path="Security">*[System[(EventID=1102)]]</Select>
  </Query>
</QueryList>
```

Zápis `Security!…` by tu byl chybně, název logu nese atribut `Path`. Je to jen začátek, celou sadu dotazů má dokumentace v dodatcích E a F.

## 6. Kontrola a rizika

- **Dorazilo to?** Události přibývají ve `WindowsEvent` a sloupec `Computer` ukazuje jednotlivé notebooky (dotaz 12).
- **Chyba na klientovi:** log **Eventlog-forwardingPlugin/Operational**.
- **Pravidla:** vestavěná pravidla, která se ptají jen `SecurityEvent`, přeposlané události nenajdou. Uprav je na `WindowsEvent` nebo použij parsery ASIM.

*Co v podkladech chybí:* postup vytvoření subscription klik za klikem a přesný XPath pro přeposlané události v DCR.

Podklady: `research/research.md`, lekce 09, a článek o WEF v `research/docs/09/`.
