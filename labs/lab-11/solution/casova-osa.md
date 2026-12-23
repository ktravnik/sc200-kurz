# Časová osa: vzorové řešení

Pozor, tady je celé řešení. Časy jsou v UTC, adresa je ve všech řádcích `198.51.100.23` (v `CloudAppEvents` Singapur).

| Od | Do | Účet | Co se stalo | Zdroj | Co z toho neplyne |
|---|---|---|---|---|---|
| 2. 11. 19:32:18 | – | tomas.kral | úspěšné přihlášení do Exchange Online, jen jeden faktor | `SigninLogs` | že se přihlásil Tomáš |
| 2. 11. 19:41:05 | – | tomas.kral | pravidlo „.“ přesouvá zprávy se slovy faktura, heslo, IT podpora do RSS Feeds a označí je jako přečtené | `OfficeActivity`, `CloudAppEvents` | že pravidlo už nějakou zprávu schovalo |
| 4. 11. 11:02:33 | – | lucie.horakova | úspěšné přihlášení do SharePoint Online, jen jeden faktor | `SigninLogs` | jak útočník heslo získal |
| 4. 11. 11:20:00 | 11:32:39 | lucie.horakova | staženo 24 dokumentů z webu `zakazky`, klient `python-requests` | `OfficeActivity` (24), `CloudAppEvents` (6) | co v dokumentech stálo |
| 4. 11. 12:05:00 | 12:06:48 | lucie.horakova (v logu jako ID 3e6db3ea…) | 10 úspěšných volání Graphu: uživatelé, skupiny, role | `MicrosoftGraphActivityLogs` | co přesně odpovědi obsahovaly a k čemu je útočník použil |
| 5. 11. 07:50:12 | 07:51:40 | lucie.horakova | dvě neúspěšná přihlášení, kód 50126 | `SigninLogs` | že útočník nemá jinou cestu dovnitř |

## Závěr pro vedoucího

- **Co spojuje oba účty:** stejná adresa. Stahování a volání Graphu spojuje navíc stejný klient `python-requests/2.32`.
- **Co prokazatelně odešlo:** 24 dokumentů `zakazka-2026100.docx` až `zakazka-2026123.docx`.
- **Co útočník zjistil o firmě:** žádal o seznamy uživatelů, skupin a rolí a dostal úspěšné odpovědi, dohromady asi 2,3 MB.
- **Co nevíme a jak to zjistíme:**
  - co je v dokumentech: Content search nebo vlastník webu
  - jestli četl Tomášovu poštu: `MailItemsAccessed` v Purview Audit, rozlišit Sync a Bind
  - jestli pravidlo schovalo zprávy: pohled do složky RSS Feeds
- **Co udělat hned:** odstranit Tomášovo pravidlo (nespoléhej, že zmizí se změnou hesla), prověřit aplikaci s `AppId` c2b040dc-5aa6-509c-a0eb-6d25cd53be42 a její oprávnění, vyžadovat MFA.

Pořadí kroků je úsudek podle dat, ne předpis z dokumentace. Než pravidlo smažeš, zapiš si jeho nastavení. Je to důkaz.
