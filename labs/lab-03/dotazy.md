# Lab 03: rozpracované dotazy

Startovní soubor k úkolům z [README.md](README.md). Místo `____` doplň správnou hodnotu, sloupec nebo tabulku. Dokud v dotazu nějaké `____` zbývá, skončí chybou. Pod každý dotaz si zapiš, co jsi našel.

## Úkol 1: Která doména posílá phishing

```text
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where EmailDirection == "____"
| summarize Zprav = count(), Dorucenych = countif(DeliveryAction == "____"), Phish = countif(ThreatTypes has "____") by ____
| sort by Phish desc, Zprav desc
```

Podezřelá doména:

## Úkol 2: Kdo zprávu dostal a kde skončila

```text
EmailEvents
| where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
| where SenderFromDomain == "____"
| project Timestamp, ____, DeliveryAction, DeliveryLocation, ThreatTypes, SenderIPv4, NetworkMessageId
| sort by Timestamp asc
```

Příjemců / v doručené poště / v nevyžádané:

## Úkol 3: Kdo klikl

```text
let Podvod = EmailEvents
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | where SenderFromDomain == "____"
    | project Doruceno = Timestamp, NetworkMessageId, RecipientEmailAddress;
Podvod
| join kind=____ (
    ____
    | where Timestamp between (datetime(2026-11-02) .. datetime(2026-11-06))
    | project Kliknuto = Timestamp, NetworkMessageId, AccountUpn, Url, ActionType, IsClickedThrough
  ) on NetworkMessageId, $left.____ == $right.____
| project Kliknuto, AccountUpn, Url, ActionType, IsClickedThrough, Prodleva = Kliknuto - Doruceno
```

Účet / čas kliknutí:

## Úkol 4: Přihlášení účtu po kliknutí

```text
SigninLogs
| where ____ between (datetime(____) .. datetime(2026-11-06))
| where UserPrincipalName =~ "____"
| project TimeGenerated, IPAddress, Location, AppDisplayName, ResultType, AuthenticationRequirement, RiskLevelDuringSignIn
| sort by TimeGenerated asc
```

Podezřelá adresa / úspěšná přihlášení / neúspěšná:

Druhý dotaz, kdo další se z té adresy hlásil, napiš celý:

```text

```

## Úkol 5: Co se spustilo na počítači

```text
DeviceProcessEvents
| where Timestamp between (datetime(____) .. datetime(2026-11-06))
| where AccountUpn =~ "____"
| project Timestamp, DeviceName, InitiatingProcessParentFileName, ____, FileName, ProcessCommandLine
| sort by Timestamp asc
```

Zařízení / podezřelá dvojice rodič a potomek:

## Úkol 6: Kam se počítač připojil

```text
DeviceNetworkEvents
| where Timestamp between (datetime(____) .. datetime(2026-11-06))
| where DeviceName startswith "____"
| where ____ =~ "powershell.exe"
| summarize Spojeni = count(), Prvni = min(Timestamp), Posledni = max(Timestamp) by RemoteIP, RemotePort
```

Adresa / počet spojení / pravidelnost:

Druhý dotaz, která další zařízení se na tu adresu připojila, napiš celý:

```text

```

## Úkol 7: Časová osa jedním dotazem

Dvě větve jsou hotové, zbylé tři doplň podle nich. Každá větev musí mít stejné čtyři sloupce.

```text
let Od = datetime(2026-11-02);
let Do = datetime(2026-11-06);
let Posta = EmailEvents
    | where Timestamp between (Od .. Do) and SenderFromDomain == "____"
    | summarize Cas = min(Timestamp), Prijemcu = dcount(RecipientEmailAddress)
    | project Cas, Zdroj = "EmailEvents", Kde = "pošta", Udalost = strcat("Phishing, příjemců: ", tostring(Prijemcu));
let Kliknuti = UrlClickEvents
    | where Timestamp between (Od .. Do) and Url has "____"
    | project Cas = Timestamp, Zdroj = "UrlClickEvents", Kde = AccountUpn, Udalost = strcat(ActionType, " ", Url);
let Prihlaseni = SigninLogs
    | ____;
let Procesy = DeviceProcessEvents
    | ____;
let Spojeni = DeviceNetworkEvents
    | ____;
union Posta, Kliknuti, Prihlaseni, Procesy, Spojeni
| sort by Cas asc
```

Výsledek přepiš do [casova-osa.md](casova-osa.md).

## Úkol 8: Stav všech příjemců

Napiš celý dotaz sám: ke každému ze šesti příjemců připoj kliknutí a sloupcem `Stav` je rozděl do tří skupin.

```text

```

Výsledek přepiš do [zasazene-entity.md](zasazene-entity.md).
