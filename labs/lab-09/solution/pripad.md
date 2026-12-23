# Řešení: případ a úkoly

Pozor, tady je celé řešení. Stav je k 5. 11. 2026, 14:00 UTC. Termíny a vlastníci jsou úsudek pro smyšlenou firmu, ne předpis Microsoftu.

## 1. Incident case

| Pole | Hodnota |
|---|---|
| Assigned to | SOC ranní směna |
| Severity | High |
| Status | In progress (nebo odpovídající stav, který tvoje firma používá) |
| Classification | True positive |
| Tags | `phishing`, `lateral-movement`, `unik-dat` |
| Due date a Due time | 5. 11. 2026, 18:00 (zadržení hotové) |

Je to **incident case**, protože jde o reakci na útok. Má **Severity**, ne Priority.

## 2. Úkoly

| # | Fáze | Úkol | Vlastník | Termín | Priorita | Stav | Hotovo, když |
|---|---|---|---|---|---|---|---|
| 0 | Zadržení | Reset hesla `lucie.horakova` | Helpdesk | 4. 11. 15:40 | Vysoká | Hotovo | pokusy ze Singapuru 5. 11. v 07:50 a 07:51 selhaly |
| 1 | Zadržení | **Isolate device** na `zk-nb-07` | SOC | 5. 11. 14:15 | Vysoká | Nový | Action center ukazuje provedenou akci a notebook už nemá nová spojení |
| 2 | Zadržení | Zakázat `svc-zaloha`, zjistit, kde všude běží, a dát zálohování nový účet | Ondřej Beneš | 5. 11. 14:15 | Vysoká | Nový | nový pokus o přihlášení selže a zálohování běží |
| 3 | Zadržení | Tomáš: zakázat účet (jinak reset hesla), odvolat relace, zkontrolovat MFA zařízení | Správce identit | 5. 11. 14:30 | Vysoká | Nový | staré heslo neplatí, relace jsou odvolané |
| 4 | Zadržení | Lucie: odvolat relace, zkontrolovat MFA zařízení, **nový reset hesla z čistého zařízení** | Správce identit | 5. 11. 14:30 | Vysoká | Nový | totéž co u Tomáše |
| 5 | Zadržení | Rozhodnout s Ondřejem o izolaci `zk-srv-file01` | SOC | 5. 11. 14:30 | Vysoká | Nový | rozhodnutí i důvod jsou v případu |
| 6 | Důkazy | **Collect investigation package** z notebooku i serveru, před jakýmkoli mazáním | SOC | 5. 11. 15:30 | Vysoká | Nový | balíčky jsou stažené a uložené |
| 7 | Odstranění | Smazat pravidlo „.“ ve schránce Tomáše, zkontrolovat přeposílání a skrytá pravidla | Správce Exchange | 5. 11. 15:30 | Vysoká | Nový | výpis pravidel je čistý |
| 8 | Odstranění | Odstranit podvodnou fakturu ze 4 doručených schránek (Lucie, Jana, Petr, Alena) a prověřit 2 složky nevyžádané pošty (Filip, Hana) | Správce Exchange | 5. 11. 16:00 | Střední | Nový | zpráva už v žádné schránce není |
| 9 | Odstranění | Zablokovat `203.0.113.145`, `198.51.100.23`, `203.0.113.77` a doménu `zelena-kancelar.example` | SOC | 5. 11. 16:00 | Vysoká | Nový | firewall ukazuje zamítnutá spojení |
| 10 | Rozsah | Seznam uniklých dat předat vedení: 24 souborů ze SharePointu a obsah `zal.7z` | SOC | 5. 11. 17:00 | Vysoká | Nový | vedení potvrdilo převzetí |
| 11 | Obnova | Notebook a server vyčistit, prověřit a teprve pak **Release from isolation** | SOC a Ondřej Beneš | 6. 11. 12:00 | Střední | Nový | kontrola po nápravě je bez nálezu |

**Proč to pořadí:**

- Úkoly 1 až 5 zastavují šíření. Kdybys začal mazáním pravidla nebo faktury, útočník má pořád notebook a účty.
- Reset hesla sám nestačí. Při kompromitovaném účtu dokumentace řadí zákaz účtu (jinak reset hesla), pak odvolání relací, kontrolu MFA zařízení a pravidel ve schránce.
- Úkol 4 opakuje reset schválně. Lucie se 5. 11. v 10:00:33 přihlásila z napadeného notebooku, takže nové heslo mohl útočník zachytit. V datech to nevidíš, je to opatrnost.
- Úkol 5 není automatický krok. Izolace serveru zastaví práci celé firmě a po přenosu 4. 11. v 10:40 už další spojení serveru na `203.0.113.145` v datech není. Rozhodni se správcem a důvod zapiš.
- Vlastník je u každého úkolu jeden, aby se nečekalo na toho druhého. Výjimkou je úkol 11, kde se před uvolněním musí shodnout dva.

Jiné termíny jsou v pořádku. Chyba je úkol bez vlastníka, nebo „Hotovo“, které nic nedokládá.

## 3. Generic case

| Pole | Hodnota |
|---|---|
| Název | Opatření po útoku z listopadu 2026 |
| Proč to není incident case | útok už neřeší, zlepšuje firmu; založíš ho ručně přes **Cases > Generic > Create** |
| Priority | High |
| Vlastník a termín | vedoucí SOC, 20. 11. 2026 |
| Linked objects | sloučený incident (cílový z 4101 a 4103) |
| Úkoly | viz níže |

1. Vyžadovat MFA i pro přihlášení, která dnes stačí jen s heslem. Obě přihlášení útočníka měla `singleFactorAuthentication`.
2. Omezit `svc-zaloha`: zakázat interaktivní přihlášení a vzdálenou plochu.
3. Napsat detekci pro servisní účet přihlášený z běžného notebooku. K napadenému serveru dnes nepřišel žádný alert.
4. Zavést pravidlo, že se u password spray vždy ověří úspěšná přihlášení z téže adresy.
5. Zkontrolovat, proč podvodná faktura skončila ve čtyřech schránkách.

## 4. Podmínky uzavření

Na **Resolved** přepni, až když:

- ☐ jsou hotové úkoly 1 až 11 a u každého je zapsaný důkaz
- ☐ 24 hodin po zadržení není žádné nové přihlášení ani spojení z adres útočníka (délka je naše volba)
- ☐ je vyplněná klasifikace i závěrečná poznámka
- ☐ žádný propojený alert nečeká na samostatné posouzení

Poslední bod je důležitý: vyřešení případu automaticky vyřeší všechny aktivní propojené alerty. Klasifikace, determination a závěrečné poznámky se uloží v případu i v incidentu.
