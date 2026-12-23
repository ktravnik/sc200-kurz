# Lab 11: řešení dotazů

Pozor, tady je celé řešení. Časy jsou v UTC. Vyplněná osa je v [casova-osa.md](casova-osa.md), karty v [karty-zdroju.md](karty-zdroju.md).

Bloky označené `kql online` používají funkci nebo tabulku, kterou pískoviště nemá.

## Úkol 1: Co se v logu běžně děje

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Pocet = count(), Uzivatelu = dcount(UserId) by OfficeWorkload, Operation
| sort by Pocet desc, Operation asc
```

Očekávaný výsledek: 5 řádků, dohromady 66 záznamů.

| OfficeWorkload | Operation | Pocet | Uzivatelu |
|---|---|---:|---:|
| SharePoint | FileDownloaded | 26 | 3 |
| SharePoint | FileAccessed | 16 | 8 |
| Exchange | MailItemsAccessed | 14 | 10 |
| SharePoint | FileModified | 8 | 7 |
| Exchange | New-InboxRule | 2 | 2 |

Nejvzácnější je `New-InboxRule`. Nápadné je `FileDownloaded`: 26 záznamů, ale jen 3 lidé. Dvě vodítka máš dřív, než znáš jakoukoli adresu.

## Úkol 2: Pravidlo ve schránce

### OfficeActivity

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation in ("New-InboxRule", "Set-InboxRule", "UpdateInboxRules")
| extend Parametr = parse_json(Parameters)
| mv-expand Parametr
| project TimeGenerated, UserId, ClientIP, Nastaveni = tostring(Parametr.Name), Hodnota = tostring(Parametr.Value)
| sort by TimeGenerated asc, Nastaveni asc
```

Očekávaný výsledek: 7 řádků, 4 k Tomášovu pravidlu (2026-11-02 19:41:05) a 3 k Haninu (2026-11-04 09:22:10).

| | Tomáš | Hana |
|---|---|---|
| Účet | tomas.kral@zelenakancelar.example | hana.ruzickova@zelenakancelar.example |
| `ClientIP` | 198.51.100.23 | 192.0.2.10 |
| `Name` | `.` | Newslettery |
| Podmínka | `SubjectOrBodyContainsWords`: faktura;heslo;IT podpora | `From`: novinky@papirnictvi-lipa.example |
| `MoveToFolder` | RSS Feeds | Newslettery |
| `MarkAsRead` | True | nenastaveno |

Operace je u obou stejná, rozhoduje obsah a kontext:

1. **Jméno.** Tečka nic neříká a v seznamu pravidel ji snadno přehlédneš.
2. **Co chytá.** Slova, kterými by si oběť všimla podvodu. Hana chytá jednoho odesílatele.
3. **Kam a jak.** Málo navštěvovaná složka a označení jako přečtené, takže nic neupozorní na novou zprávu.
4. **Odkud.** Hana pracovala z adresy, kterou používá většina firmy. Tomášovo pravidlo přišlo z adresy, která se v tomto logu objevuje jen u něj a u hromadného stahování z úkolu 4.

Alert na každé `New-InboxRule` by proto hlásil i Hanu.

### CloudAppEvents

```kql
CloudAppEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ActionType in ("New-InboxRule", "Set-InboxRule", "UpdateInboxRules")
| project Timestamp, Ucet = tostring(RawEventData.UserId), AccountDisplayName, IPAddress, CountryCode, City, UserAgent, ObjectName
```

Očekávaný výsledek: 1 řádek: 2026-11-02 19:41:07, tomas.kral@zelenakancelar.example, Tomáš Král, 198.51.100.23, SG, Singapore, Firefox 128.0, `ObjectName` je `.`.

Navíc tu máš zemi, město a zobrazované jméno. Chybí Hanino pravidlo. Čas se liší o 2 sekundy, záznamy z různých tabulek proto nikdy nespojuj na přesnou shodu času.

## Úkol 3: Co pravidlo schovalo a co útočník viděl

### Pošta po vzniku pravidla

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-02 19:41:05) .. datetime(2026-11-06))
| where RecipientEmailAddress == "tomas.kral@zelenakancelar.example"
| extend SlovoVPredmetu = Subject contains "faktura" or Subject contains "heslo" or Subject contains "IT podpora"
| project Timestamp, SenderFromAddress, Subject, SlovoVPredmetu
| sort by Timestamp asc
```

Očekávaný výsledek: 3 řádky, `SlovoVPredmetu` je u všech `false`.

| Timestamp | SenderFromAddress | Subject |
|---|---|---|
| 2026-11-03 07:21:16 | filip.marek@zelenakancelar.example | Cenová nabídka na papír |
| 2026-11-03 09:00:22 | info@doprava-sever.example | Změna kontaktní osoby |
| 2026-11-04 12:16:08 | info@ucetni-servis.example | Dotaz k reklamaci |

Pravidlo hledá slova i v **těle** zprávy a to `EmailEvents` nemá. Jestli některou ze tří zpráv přesunulo, zjistíš až pohledem na obsah, tedy přes Content search nebo přímo ve schránce.

### Přístupy k poště

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation == "MailItemsAccessed"
| summarize Zaznamu = count(), TomasovaSchranka = countif(UserId startswith "tomas.kral"), ZAdresyUtocnika = countif(ClientIP == "198.51.100.23")
```

Očekávaný výsledek: 1 řádek: `Zaznamu` 14, `TomasovaSchranka` 2, `ZAdresyUtocnika` 0.

Vzorová odpověď vedoucímu: *„Útočník se do Tomášovy schránky dostal a nastavil v ní pravidlo. Záznam o tom, že otevíral zprávy, v tomhle logu není, ale to nedokazuje, že je neviděl.“*

Nula tu znamená jen „v téhle tabulce to není“. Tabulka v cvičení navíc nemá údaj, jestli šlo o **Sync**, nebo **Bind**. V ostrém tenantu bys ho hledal v podrobnostech auditního záznamu.

## Úkol 4: Hromadné stahování

### Kdo kolik stáhl

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation == "FileDownloaded"
| summarize Souboru = dcount(OfficeObjectId) by UserId
| sort by Souboru desc, UserId asc
```

Očekávaný výsledek: 3 řádky: lucie.horakova 24, jakub.prochazka 1, michal.urban 1.

Tohle je tvoje měřítko normálu: jeden soubor na člověka za čtyři dny. Práh 20 je tedy v těchto datech hodně volný. Ve firmě ho zvol podle běžného provozu.

### Aspoň 20 souborů za hodinu

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation == "FileDownloaded"
| summarize Souboru = dcount(OfficeObjectId), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated)
    by UserId, ClientIP, UserAgent, bin(TimeGenerated, 1h)
| where Souboru >= 20
| extend Trvani = Posledni - Prvni
```

Očekávaný výsledek: 1 řádek: lucie.horakova@zelenakancelar.example, 198.51.100.23, `python-requests/2.32`, okno 2026-11-04 11:00, 24 souborů, první 11:20:00, poslední 11:32:39, `Trvani` 00:12:39.

Tři věci ukazují na skript: klient `python-requests` není prohlížeč, soubory jdou po řadě (`zakazka-2026100` až `zakazka-2026123`) a mezi staženími je vždy přesně 33 sekund.

### Proč desetiminutové okno selže

```kql
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation == "FileDownloaded" and UserId startswith "lucie.horakova"
| summarize Souboru = dcount(OfficeObjectId) by Okno = bin(TimeGenerated, 10m)
| sort by Okno asc
```

Očekávaný výsledek: 2 řádky: okno 11:20 má 19 souborů, okno 11:30 má 5.

Žádné okno nedosáhlo na 20, takže pravidlo by mlčelo, přestože se nic nezměnilo na chování útočníka. `bin()` krájí čas na pevné dílky a útok rozdělil na dva. Práh a okno proto vždy nastavuj společně. Hodinové okno má stejnou slabinu, tady jen celý útok padl do jedné hodiny.

## Úkol 5: Dvě tabulky, dva počty

```kql
let VCloudApp = CloudAppEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where ActionType == "FileDownloaded"
| distinct ObjectName;
OfficeActivity
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Operation == "FileDownloaded" and ClientIP == "198.51.100.23"
| extend IVCloudApp = SourceFileName in (VCloudApp)
| summarize Souboru = dcount(SourceFileName) by IVCloudApp
| sort by Souboru desc
```

Očekávaný výsledek: 2 řádky: `false` 18, `true` 6.

Pro seznam uniklých dokumentů použiješ `OfficeActivity`, má všech 24. Z `CloudAppEvents` bys nahlásil jen čtvrtinu. Tenhle poměr platí pro cvičná data, není to vlastnost produktu. Obecné poučení ale zůstává: rozsah úniku ověř ve víc zdrojích a napiš, ze kterého číslo pochází.

## Úkol 6: Výčet uživatelů přes Graph

### Podle cesty

```kql
MicrosoftGraphActivityLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| extend Cesta = tostring(split(RequestUri, "?")[0])
| summarize Pozadavku = count(), Uzivatelu = dcount(UserId) by Cesta
| sort by Pozadavku desc, Cesta asc
```

Očekávaný výsledek: 8 řádků, dohromady 32 požadavků. Každá cesta začíná `https://graph.microsoft.com`:

| Konec cesty | Pozadavku | Uzivatelu |
|---|---:|---:|
| /v1.0/me | 8 | 8 |
| /v1.0/users | 6 | 1 |
| /v1.0/me/drive/recent | 5 | 4 |
| /v1.0/me/photo/$value | 4 | 4 |
| /v1.0/me/messages | 3 | 3 |
| /v1.0/directoryRoles | 2 | 1 |
| /v1.0/groups | 2 | 1 |
| /v1.0/me/calendarView | 2 | 2 |

Běžné aplikace se tu ptají na `/me`, tedy na data přihlášeného člověka. Na celou firmu (`/users`, `/groups`, `/directoryRoles`) se ptal jediný účet.

V portálu můžeš cestu získat i funkcí `parse_url()`, kterou používá dokumentace:

```kql online
MicrosoftGraphActivityLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| extend Cesta = tostring(parse_url(RequestUri).Path)
| summarize Pozadavku = count(), Uzivatelu = dcount(UserId) by Cesta
| sort by Pozadavku desc, Cesta asc
```

Očekávaný výsledek: stejných 8 řádků a stejné počty, jen `Cesta` začíná až `/v1.0`. Funguje v Azure Data Exploreru s vloženým blokem `let`.

### Kdo vypisoval celou firmu

```kql
MicrosoftGraphActivityLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RequestUri has_any ("users", "groups", "directoryRoles")
| summarize Pozadavku = dcount(RequestId), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated),
    Bajtu = sum(ResponseSizeBytes), Kody = make_set(ResponseStatusCode)
    by UserId, AppId, IPAddress, UserAgent, Scopes
```

Očekávaný výsledek: 1 řádek: `UserId` 3e6db3ea-d528-5788-95f7-0365cd37ded8, `AppId` c2b040dc-5aa6-509c-a0eb-6d25cd53be42, 198.51.100.23, `python-requests/2.32`, `Scopes` User.Read.All Directory.Read.All, 10 požadavků od 2026-11-04 12:05:00 do 12:06:48, 2317640 bajtů, kódy [200].

Požadavky jdou po 12 sekundách a stejná pětice se opakuje dvakrát: dvě stránky uživatelů, skupiny, role a výběr jmen, e-mailů a pracovních pozic. Kód 200 a přes 2 MB odpovědí znamená, že skript data dostal. Co přesně v nich bylo, log neukazuje.

### Zákazy

```kql
MicrosoftGraphActivityLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| summarize Celkem = count(), Uspesne = countif(ResponseStatusCode == 200), Odmitnute = countif(ResponseStatusCode in (401, 403))
```

Očekávaný výsledek: 1 řádek: `Celkem` 32, `Uspesne` 32, `Odmitnute` 0.

Dotaz na 401 a 403 by výčet nenašel, protože token měl dost široká oprávnění. Odmítnuté požadavky prozradí toho, kdo naráží na zákaz. Úspěšného útočníka musíš hledat podle toho, **na co** se ptal.

### Totéž v advanced hunting

```kql online
GraphAPIAuditEvents
| where Timestamp > ago(7d)
| where RequestUri has_any ("users", "groups", "directoryRoles")
| summarize Pozadavku = dcount(RequestId), Kody = make_set(ResponseStatusCode) by AccountObjectId, ApplicationId, IpAddress
| sort by Pozadavku desc
```

Očekávaný výsledek: závisí na tvém tenantu, cvičná data tuhle tabulku nemají.

Pozor na jiné názvy sloupců. `ResponseStatusCode` je tu navíc text, takže se porovnává s `"403"`, a `UserAgent` v tabulce chybí.

## Úkol 7: Kdo je 3e6db3ea…?

### Jméno k ID

```kql
let Lide = CloudAppEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| distinct AccountObjectId, AccountDisplayName;
MicrosoftGraphActivityLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where IPAddress == "198.51.100.23"
| summarize Pozadavku = count() by UserId
| join kind=leftouter Lide on $left.UserId == $right.AccountObjectId
| project UserId, AccountDisplayName, Pozadavku
```

Očekávaný výsledek: 1 řádek: 3e6db3ea-d528-5788-95f7-0365cd37ded8, Lucie Horáková, 10.

`leftouter` je tu schválně. Kdyby jméno v `CloudAppEvents` chybělo, řádek by zůstal a jen by měl prázdné jméno. `inner` by ho potichu zahodil.

### Člověk a skript pod jedním účtem

```kql
MicrosoftGraphActivityLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where UserId == "3e6db3ea-d528-5788-95f7-0365cd37ded8"
| summarize Pozadavku = count(), Prvni = min(TimeGenerated) by AppId, IPAddress, UserAgent, Scopes
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky: nejdřív skript (10 požadavků od 2026-11-04 12:05:00, 198.51.100.23, `python-requests/2.32`, User.Read.All Directory.Read.All), potom 1 požadavek z 2026-11-05 06:43:08 z firemní adresy 192.0.2.10 s prohlížečem Edge a oprávněním User.Read Mail.Read.

Účet je jeden, kontexty dva. Liší se aplikace, adresa, klient i oprávnění. Proto nepiš „Lucie vypsala uživatele“, ale „účet Lucie byl použit“.

## Úkol 8: Časová osa

```kql
let Adresa = "198.51.100.23";
let Od = datetime(2026-11-02);
let Do = datetime(2026-11-06);
union
    (SigninLogs
    | where TimeGenerated between (Od .. Do) and IPAddress == Adresa
    | project Cas = TimeGenerated, Zdroj = "SigninLogs", Ucet = UserPrincipalName, Cin = strcat("přihlášení, kód ", ResultType)),
    (OfficeActivity
    | where TimeGenerated between (Od .. Do) and ClientIP == Adresa
    | project Cas = TimeGenerated, Zdroj = "OfficeActivity", Ucet = UserId, Cin = Operation),
    (CloudAppEvents
    | where Timestamp between (Od .. Do) and IPAddress == Adresa
    | project Cas = Timestamp, Zdroj = "CloudAppEvents", Ucet = tostring(RawEventData.UserId), Cin = ActionType),
    (MicrosoftGraphActivityLogs
    | where TimeGenerated between (Od .. Do) and IPAddress == Adresa
    | project Cas = TimeGenerated, Zdroj = "MicrosoftGraphActivityLogs", Ucet = UserId, Cin = "volání Graph API")
| summarize Prvni = min(Cas), Posledni = max(Cas), Pocet = count() by Zdroj, Ucet, Cin
| sort by Prvni asc
```

Očekávaný výsledek: 8 řádků, dohromady 46 záznamů.

| Prvni | Posledni | Zdroj | Účet | Cin | Pocet |
|---|---|---|---|---|---:|
| 2026-11-02 19:32:18 | 19:32:18 | SigninLogs | tomas.kral | přihlášení, kód 0 | 1 |
| 2026-11-02 19:41:05 | 19:41:05 | OfficeActivity | tomas.kral | New-InboxRule | 1 |
| 2026-11-02 19:41:07 | 19:41:07 | CloudAppEvents | tomas.kral | New-InboxRule | 1 |
| 2026-11-04 11:02:33 | 11:02:33 | SigninLogs | lucie.horakova | přihlášení, kód 0 | 1 |
| 2026-11-04 11:20:00 | 11:32:39 | OfficeActivity | lucie.horakova | FileDownloaded | 24 |
| 2026-11-04 11:20:01 | 11:31:01 | CloudAppEvents | lucie.horakova | FileDownloaded | 6 |
| 2026-11-04 12:05:00 | 12:06:48 | MicrosoftGraphActivityLogs | 3e6db3ea… | volání Graph API | 10 |
| 2026-11-05 07:50:12 | 07:51:40 | SigninLogs | lucie.horakova | přihlášení, kód 50126 | 2 |

Řádky z `OfficeActivity` a `CloudAppEvents` popisují tytéž činy, proto počty nesčítej. Kód 0 je úspěch, 50126 špatné jméno nebo heslo.

## Úkol 9: Příjemci podvodné zprávy

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where SenderFromAddress == "fakturace@zelena-kancelar.example"
| summarize Prijemcu = dcount(RecipientEmailAddress) by DeliveryLocation, Subject
| sort by Prijemcu desc
```

Očekávaný výsledek: 2 řádky s předmětem „Faktura 2026-1187 k úhradě“: Inbox/folder 4 příjemci, Junk folder 2.

Šest schránek je kontrolní číslo pro kartu B. `EmailEvents` říká, kam zpráva dorazila. Kde leží teď, a jestli ji někdo nepřeposlal pod jiným předmětem, řekne až hledání v obsahu.
