# Karty: vzorové řešení

| Karta | Zdroj | Jednou větou |
|---|---|---|
| A | AUD | ptáš se na čin |
| B | CS | hledáš zprávy, ne čin |
| C | AUD | stažení je čin |
| D | GR | ptal se program přes API |
| E | CS | hledáš text v dokumentech |
| F | AUD | přístup k poště je auditní operace |
| G | AUD | i vyšetřovatelé se auditují |
| H | NIC | co se nesbíralo, nenajdeš |
| I | CS | chybí role, ne nástroj |

## Karta A: Zmizelé faktury

**AUD.** Operace `New-InboxRule`, `Set-InboxRule` a `UpdateInboxRules`, uživatel Tomáš. V Sentinelu totéž najdeš v `OfficeActivity` (úkol 2). Content search by našel zprávy o fakturách, ne autora pravidla.

## Karta B: Kopie podvodné zprávy

**CS.** Zdroj dat jsou všechny schránky. Dotaz do pole *KeyQL*:

```text
(From:fakturace@zelena-kancelar.example) AND (Subject:"Faktura 2026-1187")
```

Čekáš **6 schránek**: podle `EmailEvents` dorazila zpráva čtyřem lidem do doručené pošty a dvěma do nevyžádané. Když vyjde víc, někdo ji možná přeposlal. Když míň, někdo ji možná smazal. Smazání dohledáš zase v Auditu.

Nejdřív spusť **Statistics** a **Sample**, teprve potom exportuj.

## Karta C: Odnesené zakázky

**AUD.** Operace `FileDownloaded`, účet Lucie, adresa `198.51.100.23`. Vyjde 24 dokumentů. Content search ukáže, že dokumenty existují a co v nich je, ale ne kdo je stáhl. V Graph logu u této adresy žádné volání na soubory není, jen `/users`, `/groups` a `/directoryRoles`.

## Karta D: Seznam zaměstnanců

**GR.** Cesty `/users`, `/groups` a `/directoryRoles`, kód 200. Vyjde 10 požadavků. Že skript odpověď dostal, poznáš z kódu a velikosti, konkrétní obsah v logu není.

## Karta E: Hesla v dokumentech

**CS.** Zdroj dat je SharePoint. Dotaz do pole *KeyQL*:

```text
heslo AND VPN
```

`heslo VPN` by vrátilo dokumenty s **aspoň jedním** z obou slov, protože mezera znamená OR. Malé `and` není operátor. A pole *Keyword* bere i velké `AND` jako obyčejné slovo.

## Karta F: Četl Tomášovu poštu?

**AUD.** Sync ve stejném kontextu jako útočník znamená, že předpokládáš kompromitaci **celé schránky**. Kontext porovnáš podle `ClientIPAddress`, `ClientInfoString`, `SessionId` a `UserId`.

Nesmíš tvrdit, že útočník zprávy četl. Záznam dokládá přístup, ne přečtení. K jednotlivým zprávám vede **Bind** a `InternetMessageId`.

`MailItemsAccessed` je už v Audit (Standard), Premium kvůli němu nepotřebuješ.

## Karta G: Kdo vyvezl důkazy

**AUD.** Operace `PurviewSearchExportJobSubmitted`. Vytvoření hledání je `PurviewSearchAdded`.

## Karta H: Logy, které nikdo nezapnul

**NIC.** Graph activity logs se bez diagnostic settings nikam neposílají, minulý týden z nich tedy nezískají. Audit (Standard) běží ve výchozím stavu, takže činy v Exchange nebo SharePointu dohledat zkus. Volání Graphu ale nenahradí.

Teď mají zapnout diagnostic settings a vybrat cíl:

| Cíl | K čemu |
|---|---|
| Log Analytics | analýza v KQL |
| Azure Storage | dlouhodobé uložení |
| Event Hubs | předání externímu SIEM |

Potřebují Microsoft Entra ID P1 nebo P2, Azure subscription a nejméně roli Security Administrator.

## Karta I: Smazat to všem

**CS.** Chybí jí role **Search And Purge**. V Purview ji ve výchozím stavu má jen **Organization Management**, ne eDiscovery Manager.

S Defender for Office 365 Plan 2 Microsoft doporučuje nápravu škodlivých e-mailů přímo v něm (lekce 17).

Rozdíl, který si zapamatuj: **SoftDelete** přesune zprávu do Recoverable Items a uživatel ji může obnovit. **HardDelete** ji přesune do Purges mimo jeho dosah. Při holdu zůstane zachovaná.
