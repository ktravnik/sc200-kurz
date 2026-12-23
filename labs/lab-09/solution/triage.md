# Řešení: triage fronty

Pozor, tady je celé řešení. Důkazy jsou v [reseni.kql.md](reseni.kql.md). Časy jsou v UTC.

## 1. Pořadí

| Incident | Závažnost z fronty | Pořadí | Důvod |
|---|---|---|---|
| 4103 | High | 1 | Notebook ovládaný zvenku je stále v síti, ze serveru odešlo 46,3 MB a ze SharePointu 24 souborů. |
| 4101 | High | 2 | Spray uspěl, útočník měl Tomášovu schránku a zásah na účtu není nikde zapsaný. Je to stejný útok jako 4103, řeš je společně. |
| 4105 | Low | 3 | Po dvou ukradených účtech stojí každé cizí přihlášení za pět minut kontroly. Ověřeno, jde zavřít. |
| 4104 | Low | 4 | Bez identifikace zprávy nejde rozhodnout, ale Eva není mezi příjemci podvodné faktury. |
| 4102 | Informational | 5 | Program byl zastaven a na notebooku po něm není další stopa. |

Pořadí 4104 a 4102 můžeš prohodit. Prohodit 4101 a 4105 už ne.

Dvě poznámky:

- Závažnost incidentu odpovídá nejvyšší závažnosti jeho alertů. Neříká, jestli útok ještě běží. To jsi musel zjistit z dat.
- Fronta v Defender portal ve výchozím stavu ukazuje jen High, Medium a Low. Incident 4102 bys v ní bez úpravy filtru neviděl.

## 2. Klasifikace

| Incident | Defender portal | Azure portal | Důkaz | Uzavřít teď? |
|---|---|---|---|---|
| 4101 | **True positive** | **True Positive** | úspěšné přihlášení 2. 11. 02:36:53, pravidlo „.“ v 19:41:05 | Ne, účet není zabezpečený |
| 4103 | **True positive** | **True Positive** | Word spustil PowerShell, spojení na `203.0.113.145`, boční pohyb, odeslaná data | Ne, zadržení neproběhlo |
| 4105 | **Informational, expected activity** | **Benign Positive** | stejný notebook, MFA, cesta a VPN ověřené zpětným voláním | Ano |
| 4102 | **True positive** | **True Positive** | detekce správně poznala nežádoucí program a zastavila ho | Ano |
| 4104 | **Not set** | **Undetermined**, až když se zpráva nenajde | alert nemá `NetworkMessageId`, v `EmailEvents` není pro Evu žádný řádek | Ne, nejdřív dohledat zprávu |

**Proč 4105 není False positive:** přihlášení z neobvyklého místa se opravdu stalo. Detekce se nespletla, jen šlo o očekávanou aktivitu.

**Proč 4102 není False positive:** *prevented* znamená „povedlo se zastavit“, ne „nic tam nebylo“. Kdyby šlo o program, který firma schválila, zvolil bys Informational, expected activity.

**Proč 4104 nezavírat odhadem:** Not set je prázdná hodnota, ne závěr. Přiřaď si ho, zeptej se Evy, o kterou zprávu šlo, a najdi ji v **Actions & submissions > Submissions** na kartě **User reported**.

## 3. Sloučení

- **Které:** 4101 a 4103.
- **Důkaz:** oba účty se přihlásily z `198.51.100.23` a adresa je v důkazech obou incidentů. Navíc Tomášovo pravidlo schovává zprávy se slovem „faktura“ a druhý den přišla podvodná faktura. To je jen podpůrná stopa: Tomáš ji podle `EmailEvents` nedostal.
- **Co změnit předem:** **Assigned to**. Jeden incident má noční směna, druhý ranní. Hodnoty musí být shodné, nebo aspoň jedna prázdná. Classification je u obou Not set a determination prázdná, ty nebrání. Klasifikaci vyplň až po sloučení, ať ji nemusíš hlídat dvakrát.
- **Postup:** označ oba > **Merge incidents** > důvod > potvrď.
- **Cílový incident** vybírá vždy Defender. Zdrojový se zavře a dostane tag `Redirected`.

## 4. Cizí komentáře

„Nikdo se nepřihlásil“ od noční směny neplatí. Ze 44 pokusů jeden uspěl. Do incidentu napiš opravu jako nový komentář, cizí text neupravuj: v Azure portal ho smí upravit jen autor a smazat jen Microsoft Sentinel Contributor.
