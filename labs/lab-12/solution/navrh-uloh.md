# Návrh summary rule a KQL jobu: řešení

## Část A: Summary rule nad firewallem

| Pole průvodce | Volba | Proč |
|---|---|---|
| Name | Souhrn firewallu po hodinách | Z názvu je poznat zdroj i okno. |
| Destination table | `FirewallSouhrn_CL` | Nová tabulka summary rule má příponu `_CL`. |
| Dotaz | úkol 5a, verze bez filtru času | Seskupení podle zdroje, cíle a akce stačí na otázku H3. |
| Frekvence | 1 hodina | Povoleno je 20 minut až 24 hodin. Hodina dá přehled týž den a řádků je méně než při 20 minutách. |
| Zpoždění | například 15 minut | Pozdě doručené záznamy by jinak v souhrnu chyběly. Číslo je odhad, uprav ho podle skutečného zpoždění firewallu. |
| SummaryLogs | ano | Uvidíš historii a selhání běhů. Počítej s tím, že stojí navíc. |

1. Ne. Okno určuje plán pravidla. Cvičný dotaz filtr má jen proto, že běží jednou nad pevnými daty.
2. Porty, protokol, přijaté bajty a přesný čas. Nezeptáš se na rytmus z H1 ani na to, kterým portem data odešla. Pro detail se vrať do `CommonSecurityLog`.
3. **Microsoft Sentinel Contributor**. Pro vytvoření v Defender portal musí být připojený i workspace.
4. Zmenším okno jednoho běhu (`binSize`), nebo počet vrácených záznamů, například filtrem na `DeviceAction == "allow"`.

## Část B: KQL job nad historií přihlášení

| Pole průvodce | Volba | Proč |
|---|---|---|
| Název jobu | `ZemePrihlaseni180dni` | Unikátní v tenantu, bez `#` a `-`. |
| Cílová vrstva | analytics tier | Tabulku chci používat v lovu v Advanced hunting. |
| Tabulka | zadám `ZemePrihlaseni`, vznikne `ZemePrihlaseni_KQL_CL` | Nová tabulka v analytics tier dostane příponu `_KQL_CL`. V data lake by to bylo `_KQL`. |
| Zdroj a období | `SigninLogs`, 180 dní | Čtyři dny neukážou, kam lidé běžně jezdí. |
| Konec okna | `now() - 15m` | Nová data dorazí do lake typicky do 15 minut. |
| Spuštění | One time | Baseline potřebuju jednou, pak ji zkontroluju. Plán přidám, až se osvědčí. |

Kdyby job běžel podle plánu, zapisoval by do stejné tabulky pořád další sady řádků. Dotaz nad ní by pak musel vybrat jen tu poslední.

1. Summary rule vidí jen 1 den zpět, KQL job až 12 let.
2. `TimeGenerated` starší než dva dny se při zápisu přepíše. Vlastní sloupce zůstanou.
3. Můžou se zapsat jen částečné výsledky. Baseline s dírou je horší než žádná, proto zkontroluj **View history**.
4. Hned se spustí.

Pozor na otrávenou baseline z úkolu 6b. Než tabulku začneš brát jako „normální stav“, projdi v ní kombinace s jediným přihlášením bez MFA.

## Rozhodni sám

| Situace | Nástroj | Proč |
|---|---|---|
| Rychle ověřit nápad na datech z posledních dvou dnů | hunting query | Odpověď hned, nic se neukládá. |
| Každou hodinu součty z firewallu pro přehled | summary rule | Pravidelný souhrn z čerstvých dat. |
| Za půl roku spojit přihlášení s událostmi Office | KQL job | Dlouhá historie a `join` více tabulek. |
| Najít jednu IP adresu v obřím archivu jedné tabulky, starším než onboarding do data lake | search job | Jedna tabulka bez `join`; starší data než onboarding KQL job nemá. |
| Obohatit nález, vykreslit ho a postup předat kolegovi | notebook | Text, kód a výsledky v jednom souboru. |
