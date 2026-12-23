# Lab 03: řešení v KQL

Otevři až po vlastním pokusu. Každý blok je samostatný dotaz a jde celý zkopírovat do pískoviště. Všechny časy jsou v UTC.

## Úkol 1: Která doména posílá phishing

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where EmailDirection == "Inbound"
| summarize Zprav = count(), Dorucenych = countif(DeliveryAction == "Delivered"), Phish = countif(ThreatTypes has "Phish") by SenderFromDomain
| sort by Phish desc, Zprav desc, SenderFromDomain asc
```

Očekávaný výsledek: 6 řádků. První je `zelena-kancelar.example`: 6 zpráv, 4 doručené, 2 s verdiktem Phish. Ostatní domény mají Phish 0.

| SenderFromDomain | Zprav | Dorucenych | Phish |
|---|---:|---:|---:|
| zelena-kancelar.example | 6 | 4 | 2 |
| nabytek-jasan.example | 12 | 12 | 0 |
| doprava-sever.example | 7 | 7 | 0 |
| ucetni-servis.example | 7 | 7 | 0 |
| papirnictvi-lipa.example | 4 | 4 | 0 |
| slevy-zdarma.example | 3 | 0 | 0 |

Pravá firemní doména je `zelenakancelar.example`, bez pomlčky. `slevy-zdarma.example` je spam, skončil v nevyžádané poště a do případu nepatří.

## Úkol 2: Kdo zprávu dostal a kde skončila

```kql
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where SenderFromDomain == "zelena-kancelar.example"
| project Timestamp, RecipientEmailAddress, DeliveryAction, DeliveryLocation, ThreatTypes, SenderIPv4, NetworkMessageId
| sort by Timestamp asc
```

Očekávaný výsledek: 6 řádků z 3. 11. mezi 08:14:20 a 08:14:25, všechny se stejným `NetworkMessageId` (676e2ea5-8637-415d-9115-230b325df37b) a adresou odesílatele 198.51.100.66.

| Příjemce | DeliveryAction | DeliveryLocation | ThreatTypes |
|---|---|---|---|
| lucie.horakova | Delivered | Inbox/folder | prázdné |
| jana.mala | Delivered | Inbox/folder | prázdné |
| petr.svoboda | Delivered | Inbox/folder | prázdné |
| alena.kucerova | Delivered | Inbox/folder | prázdné |
| filip.marek | Junked | Junk folder | Phish |
| hana.ruzickova | Junked | Junk folder | Phish |

Pozor na past: filtr `ThreatTypes has "Phish"` by našel jen dva řádky a právě čtyři doručené zprávy by ti utekly. Verdikt použij k nalezení kampaně, příjemce pak hledej podle domény nebo `NetworkMessageId`.

## Úkol 3: Kdo klikl

```kql
let Podvod = EmailEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where SenderFromDomain == "zelena-kancelar.example"
    | project Doruceno = Timestamp, NetworkMessageId, RecipientEmailAddress;
Podvod
| join kind=inner (
    UrlClickEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | project Kliknuto = Timestamp, NetworkMessageId, AccountUpn, Url, ActionType, IsClickedThrough
  ) on NetworkMessageId, $left.RecipientEmailAddress == $right.AccountUpn
| project Kliknuto, AccountUpn, Url, ActionType, IsClickedThrough, Prodleva = Kliknuto - Doruceno
```

Očekávaný výsledek: 1 řádek. Dne 3. 11. v 08:37:44 klikl účet lucie.horakova@zelenakancelar.example na `https://dokumenty.zelena-kancelar.example/faktura-2026-1187`, `ActionType` je ClickAllowed, `IsClickedThrough` true, prodleva 00:23:24.

Spojuje se přes dva klíče: zprávu a příjemce. Se samotným `NetworkMessageId` by se jedno kliknutí spárovalo se všemi šesti příjemci a dostal bys 6 řádků.

### Kontrola: neklikl někdo na doménu odjinud?

```kql
UrlClickEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where Url has "zelena-kancelar.example"
| project Timestamp, AccountUpn, Workload, Url, ActionType
```

Očekávaný výsledek: 1 řádek, stejné kliknutí účtu lucie.horakova, `Workload` je Email.

Kontrola nezávisí na e-mailu, zachytila by tedy i odkaz přeposlaný přes Teams. Adresy `intranet.zelenakancelar.example` nevrátí, protože v nich pomlčka není.

## Úkol 4: Přihlášení účtu po kliknutí

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-03 08:37:44) .. datetime(2026-11-06))
| where UserPrincipalName =~ "lucie.horakova@zelenakancelar.example"
| project TimeGenerated, IPAddress, Location, AppDisplayName, ResultType, AuthenticationRequirement, RiskLevelDuringSignIn
| sort by TimeGenerated asc
```

Očekávaný výsledek: 7 řádků, z toho 3 ze Singapuru (SG) z adresy 198.51.100.23: úspěch 4. 11. v 11:02:33 a dva neúspěchy 5. 11. v 07:50:12 a 07:51:40.

| Čas | IP | Země | ResultType | Hodnocení |
|---|---|---|---|---|
| 3. 11. 09:57:36 | 192.0.2.10 | CZ | 0 | běžné |
| 4. 11. 07:32:44 | 198.51.100.107 | CZ | 0 | běžné, s MFA |
| 4. 11. 11:02:33 | 198.51.100.23 | SG | 0 | **podezřelé**, bez MFA, riziko high |
| 4. 11. 13:26:42 | 192.0.2.10 | CZ | 0 | běžné |
| 5. 11. 07:50:12 | 198.51.100.23 | SG | 50126 | **podezřelé**, špatné heslo |
| 5. 11. 07:51:40 | 198.51.100.23 | SG | 50126 | **podezřelé**, špatné heslo |
| 5. 11. 10:00:33 | 192.0.2.10 | CZ | 0 | běžné |

`SigninLogs` je tabulka Sentinelu, proto čas hledej v `TimeGenerated`. `ResultType` je text: `"0"` znamená úspěch, `"50126"` neplatné jméno nebo heslo. Adresa 198.51.100.107 začíná podobně jako ta útočníkova, ale přihlášení je z Česka, s MFA a ze známého počítače. Porovnávej vždy celou adresu.

### Kdo další se hlásil z podezřelé adresy

```kql
SigninLogs
| where TimeGenerated between (datetime(2026-11-02) .. datetime(2026-11-06))
| where IPAddress == "198.51.100.23"
| summarize Pokusu = count(), Uspesnych = countif(ResultType == "0"), Prvni = min(TimeGenerated), Posledni = max(TimeGenerated) by UserPrincipalName
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky. tomas.kral má 1 pokus, 1 úspěšný, 2. 11. v 19:32:18. lucie.horakova má 3 pokusy, 1 úspěšný, od 4. 11. 11:02:33 do 5. 11. 07:51:40.

Účet tomas.kral byl zneužitý **dřív, než phishing dorazil**, a zprávu ani nedostal. Tenhle phishing tedy jeho zneužití nezpůsobil. Do seznamu entit ale patří jako související nález, protože ho spojuje stejná adresa. Jeho příběh řeší jiný lab.

## Úkol 5: Co se spustilo na počítači

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-03 08:37:44) .. datetime(2026-11-06))
| where AccountUpn =~ "lucie.horakova@zelenakancelar.example"
| project Timestamp, DeviceName, InitiatingProcessParentFileName, InitiatingProcessFileName, FileName, ProcessCommandLine
| sort by Timestamp asc
```

Očekávaný výsledek: 7 řádků, všechny ze zařízení zk-nb-07.zelenakancelar.example.

| Čas | Rodič | Nový proces | Co to znamená |
|---|---|---|---|
| 3. 11. 08:40:51 | explorer.exe | winword.exe | otevření `faktura-2026-1187.docm` z Downloads |
| 3. 11. 08:41:07 | winword.exe | powershell.exe | Word spustil PowerShell s `-EncodedCommand` |
| 3. 11. 08:44:34 | winword.exe | splwow64.exe | běžný šum, dokument `nabidka.docx` |
| 3. 11. 09:05:10 | powershell.exe | whoami.exe | průzkum: kdo jsem |
| 3. 11. 09:05:42 | powershell.exe | net.exe | průzkum: kdo je v Domain Admins |
| 3. 11. 09:06:30 | powershell.exe | nltest.exe | průzkum: seznam řadičů domény |
| 4. 11. 10:11:49 | powershell.exe | mstsc.exe | vzdálená plocha na zk-srv-file01 |

`FileName` je proces, který vznikl, `InitiatingProcessFileName` ten, který ho spustil. `splwow64.exe` spouští Word i na jiných počítačích firmy a pokaždé se stejným dokumentem, k útoku nepatří.

### Je kódovaný PowerShell podezřelý vždycky?

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where FileName =~ "powershell.exe" and ProcessCommandLine has "EncodedCommand"
| summarize Spusteni = count(), Zarizeni = dcount(DeviceName) by InitiatingProcessFileName, AccountName
| sort by Spusteni desc
```

Očekávaný výsledek: 2 řádky. zk-sprava.exe pod účtem system má 4 spuštění na 4 zařízeních, winword.exe pod účtem lucie.horakova 1 spuštění na 1 zařízení.

`zk-sprava.exe` je v těchto datech nástroj správy zařízení. Samotný přepínač proto nestačí, rozhoduje rodičovský proces.

## Úkol 6: Kam se počítač připojil

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-03 08:41:07) .. datetime(2026-11-06))
| where DeviceName startswith "zk-nb-07"
| where InitiatingProcessFileName =~ "powershell.exe"
| summarize Spojeni = count(), Prvni = min(Timestamp), Posledni = max(Timestamp) by RemoteIP, RemotePort
| extend PrumernyOdstup = (Posledni - Prvni) / (Spojeni - 1)
```

Očekávaný výsledek: 1 řádek. Adresa 203.0.113.145, port 443, 10 spojení, první 3. 11. v 08:42:18, poslední 3. 11. ve 13:12:05, průměrný odstup 00:29:58 (a zlomky sekundy).

Téměř přesných 30 minut mezi spojeními je typická stopa automatu. Říká se tomu beaconing: škodlivý kód se pravidelně hlásí řídicímu serveru (C2, *command and control*). `DeviceNetworkEvents` nemá `FileName`, proces je v `InitiatingProcessFileName`.

### Kdo další mluvil se stejnou adresou

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where RemoteIP == "203.0.113.145"
| summarize Spojeni = count(), Prvni = min(Timestamp) by DeviceName, InitiatingProcessFileName, InitiatingProcessAccountName
| sort by Prvni asc
```

Očekávaný výsledek: 2 řádky. zk-nb-07 (powershell.exe, lucie.horakova) má 10 spojení od 3. 11. 08:42:18, zk-srv-file01 (curl.exe, svc-zaloha) 1 spojení 4. 11. v 10:40:30.

Incident se tedy netýká jen notebooku. Přibyl server a účet `svc-zaloha`.

### Jak se útočník dostal na server

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-03 08:41:07) .. datetime(2026-11-06))
| where DeviceName startswith "zk-nb-07" and RemoteIPType == "Private"
| project Timestamp, RemoteIP, RemotePort, InitiatingProcessFileName, InitiatingProcessCommandLine
```

Očekávaný výsledek: 1 řádek. Dne 4. 11. v 10:11:54 se mstsc.exe připojil na 10.20.0.10, port 3389, příkazem `mstsc.exe /v:zk-srv-file01`.

Port 3389 je vzdálená plocha (RDP). Podobné spojení má ze zk-nb-06 i ondrej.benes, ten je ale správce serveru a spojení nespustil PowerShell z Wordu.

### Co běželo na serveru

```kql
DeviceProcessEvents
| where Timestamp between (datetime(2026-11-04 10:11:54) .. datetime(2026-11-06))
| where DeviceName startswith "zk-srv-file01"
| project Timestamp, AccountName, InitiatingProcessFileName, FileName, ProcessCommandLine
```

Očekávaný výsledek: 1 řádek. Dne 4. 11. v 10:31:40 účet svc-zaloha spustil z cmd.exe příkaz `7z.exe a zal.7z`.

Devět minut po zabalení archivu odchází spojení na 203.0.113.145. To ukazuje na vynesení dat. Objem přenosu v těchto pěti tabulkách není, netvrď ho jako prokázaný.

## Úkol 7: Časová osa jedním dotazem

```kql
let Od = datetime(2026-11-02);
let Do = datetime(2026-11-06);
let Kdo = "lucie.horakova@zelenakancelar.example";
let Posta = EmailEvents
    | where Timestamp between (Od .. Do) and SenderFromDomain == "zelena-kancelar.example"
    | summarize Cas = min(Timestamp), Prijemcu = dcount(RecipientEmailAddress), Dorucenych = countif(DeliveryAction == "Delivered")
    | project Cas, Zdroj = "EmailEvents", Kde = "pošta", Udalost = strcat("Phishing, příjemců: ", tostring(Prijemcu), ", doručeno: ", tostring(Dorucenych));
let Kliknuti = UrlClickEvents
    | where Timestamp between (Od .. Do) and Url has "zelena-kancelar.example"
    | project Cas = Timestamp, Zdroj = "UrlClickEvents", Kde = AccountUpn, Udalost = strcat(ActionType, " ", Url);
let Prihlaseni = SigninLogs
    | where TimeGenerated between (Od .. Do) and UserPrincipalName =~ Kdo and IPAddress == "198.51.100.23"
    | project Cas = TimeGenerated, Zdroj = "SigninLogs", Kde = UserPrincipalName, Udalost = strcat(Location, " ", IPAddress, " ResultType ", ResultType);
let Procesy = DeviceProcessEvents
    | where Timestamp between (Od .. Do)
    | where ProcessCommandLine has "faktura-2026-1187" or InitiatingProcessCommandLine has "faktura-2026-1187" or InitiatingProcessParentFileName =~ "winword.exe" or AccountName == "svc-zaloha"
    | project Cas = Timestamp, Zdroj = "DeviceProcessEvents", Kde = DeviceName, Udalost = strcat(InitiatingProcessFileName, " spustil ", FileName);
let RidiciServer = DeviceNetworkEvents
    | where Timestamp between (Od .. Do) and RemoteIP == "203.0.113.145"
    | summarize Cas = min(Timestamp), Spojeni = count() by DeviceName, InitiatingProcessFileName
    | project Cas, Zdroj = "DeviceNetworkEvents", Kde = DeviceName, Udalost = strcat(InitiatingProcessFileName, " na 203.0.113.145, spojení: ", tostring(Spojeni));
let VzdalenaPlocha = DeviceNetworkEvents
    | where Timestamp between (Od .. Do) and DeviceName startswith "zk-nb-07" and RemotePort == 3389
    | project Cas = Timestamp, Zdroj = "DeviceNetworkEvents", Kde = DeviceName, Udalost = strcat("RDP na ", RemoteIP);
union Posta, Kliknuti, Prihlaseni, Procesy, RidiciServer, VzdalenaPlocha
| sort by Cas asc
```

Očekávaný výsledek: 15 řádků, první 3. 11. v 08:14:20 (phishing), poslední 5. 11. v 07:51:40 (neúspěšné přihlášení ze Singapuru).

Podle zdrojů: 1 řádek z EmailEvents, 1 z UrlClickEvents, 3 ze SigninLogs, 7 z DeviceProcessEvents a 3 z DeviceNetworkEvents. Každá větev má stejné čtyři sloupce, proto je `union` poskládá pod sebe. Deset spojení notebooku na řídicí server je shrnuto do jednoho řádku s prvním časem. Hotovou osu s komentářem najdeš v [casova-osa.md](casova-osa.md).

## Úkol 8: Stav všech příjemců

```kql
let Kliky = UrlClickEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where Url has "zelena-kancelar.example"
    | project NetworkMessageId, AccountUpn;
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where SenderFromDomain == "zelena-kancelar.example"
| join kind=leftouter Kliky on NetworkMessageId, $left.RecipientEmailAddress == $right.AccountUpn
| extend Stav = case(isnotempty(AccountUpn), "1 klikl", DeliveryAction == "Delivered", "2 zpráva ve schránce", "3 nevyžádaná pošta")
| project Stav, RecipientEmailAddress, DeliveryLocation
| sort by Stav asc, RecipientEmailAddress asc
```

Očekávaný výsledek: 6 řádků. „1 klikl“ má lucie.horakova; „2 zpráva ve schránce“ alena.kucerova, jana.mala a petr.svoboda; „3 nevyžádaná pošta“ filip.marek a hana.ruzickova.

`leftouter` nechá i příjemce bez kliknutí. S `inner` by zbyl jediný řádek a na tři další schránky, kde zpráva leží, bys zapomněl. Celý seznam je v [zasazene-entity.md](zasazene-entity.md).

## Bonus A: Co řekne threat intelligence

```kql
DeviceNetworkEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| lookup kind=inner (
    ThreatIntelIndicators
    | where ObservableKey == "ipv4-addr:value" and IsActive == true
    | project RemoteIP = ObservableValue, Confidence, Tags
  ) on RemoteIP
| summarize Spojeni = count(), Zarizeni = dcount(DeviceName) by RemoteIP, Confidence, Tags
```

Očekávaný výsledek: 1 řádek. Adresa 203.0.113.145, Confidence 90, Tags c2, 11 spojení ze 2 zařízení.

Bez podmínky `IsActive == true` by přibyla adresa 192.0.2.143. Její indikátor je neaktivní a prošlý, dnes na ní běží web s počasím.

## Bonus B: Chybějící článek mezi kliknutím a Wordem

```kql
DeviceFileEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where FileName == "faktura-2026-1187.docm"
| project Timestamp, DeviceName, ActionType, InitiatingProcessFileName, FolderPath, FileOriginUrl, SHA1
```

Očekávaný výsledek: 1 řádek. Dne 3. 11. v 08:39:02 vytvořil msedge.exe na zk-nb-07 soubor ve složce Downloads, `FileOriginUrl` je odkaz z e-mailu a SHA1 je 0661fd5e4c42abbc34414e200d78f7fb0d041814.

Tenhle řádek spojuje kliknutí s otevřením dokumentu. Otisk SHA1 si připiš mezi entity.
