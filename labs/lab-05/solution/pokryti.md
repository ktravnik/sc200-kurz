# Tabulka pokrytí: vzorové řešení

Časy jsou v UTC. Alerty pocházejí z úkolu 7, pravidla z úkolů 2, 3 a 6 v [reseni.kql.md](reseni.kql.md).

| # | Čas | Krok útoku | Taktika | Technika | Alert Microsoftu | Moje pravidlo | Stav |
|---:|---|---|---|---|---|---|---|
| 1 | 2. 11. 02:10 | Hesla k 22 účtům z jedné adresy | Credential Access | T1110.003 Password Spraying | Password Spray | – | pokryto |
| 2 | 2. 11. 03:05 | Pokusy o SSH na webový server | Credential Access | T1110 Brute Force | žádný | – | díra |
| 3 | 2. 11. 19:32 | Přihlášení ze Singapuru | Initial Access | T1078 Valid Accounts | žádný | – | díra |
| 4 | 2. 11. 19:41 | Pravidlo ve schránce | Defense Evasion | T1564.008 Email Hiding Rules | Suspicious inbox manipulation rule | – | pokryto |
| 5 | 3. 11. 08:14 | Phishing z podobné domény | není v podkladech | není v podkladech | žádný | – | díra |
| 6 | 3. 11. 08:41 | Word spustil PowerShell | Execution | T1059.001 PowerShell | Suspicious PowerShell command line | A | pokryto |
| 7 | 3. 11. 08:42 | Spojení na řídicí server | Command and Control | T1071.001 Web Protocols | Connection to a custom network indicator | – | pokryto |
| 8 | 3. 11. 09:05 | Průzkum sítě a skupin | Discovery | T1069.002 Domain Group, T1018 Remote System Discovery | žádný | C | **nově** |
| 9 | 4. 11. 09:48 | Hádání hesla k svc-zaloha | Credential Access | T1110.001 Password Guessing | žádný | B | **nově** |
| 10 | 4. 11. 10:12 | Úspěšné RDP na server | Lateral Movement | T1021 Remote Services | žádný | – | díra |
| 11 | 4. 11. 10:40 | Archiv odchází na řídicí server | Exfiltration | T1041 Exfiltration Over C2 Channel | žádný | – (D z bonusu) | díra, s D nově |
| 12 | 4. 11. 11:20 | Hromadné stažení ze SharePointu | Collection | T1213.002 Sharepoint | Mass download by a single user | – | pokryto |
| 13 | 4. 11. 12:05 | Výpis uživatelů přes Graph API | Discovery | T1087.004 Cloud Account | žádný | – | díra |

## Souhrn

| Otázka | Odpověď |
|---|---|
| Kolik kroků z 13 pokryly alerty Microsoftu? | 5 (řádky 1, 4, 6, 7, 12) |
| Kolik jich přidala moje pravidla? | 2 (řádky 8 a 9), celkem 7. S pravidlem D 3, celkem 8. |
| Které moje pravidlo hlídá totéž co existující alert? Má i tak smysl? | Pravidlo A. Pokrytí nezvýší. Smysl má, když chceš vlastní akci nebo vlastní rozsah. Jinak by jen přidalo druhý alert k témuž. |
| Kterou díru bych zavřel jako první a čím? | Řádek 11. Únik dat má nejhorší dopad a pravidlo D je hotové. Potom řádek 10: `RemoteInteractive` přihlášení k serveru účtem, který není správce. |

## Jak tabulku číst

- **Technika v tabulce neznamená, že jsi v bezpečí.** Pravidlo B najde hádání hesla na zařízeních v Defender for Endpoint. Stejná taktika na linuxovém serveru (řádek 2) zůstává dírou, protože její stopa je v `Syslog`.
- **Alert musí patřit ke kroku.** V `AlertInfo` je i „Unfamiliar sign-in properties“. Podle `AlertEvidence` se týká michal.urban, ne přihlášení ze Singapuru. Podobně „Email reported by user as not junk“ patří eva.novotna a phishing nepokrývá.
- **Čas rozhoduje.** Alert k řádku 6 přišel v 08:52, asi 11 minut po události. Ještě před průzkumem, ale jen kdyby ho někdo hned otevřel.
- **Matice v Sentinelu ukáže něco jiného.** Počítá aktivní scheduled a NRT analytická pravidla. Zobrazení custom detections je *Planned*, takže si jejich pokrytí zatím veď sám.

U řádku 5 techniku podklady kurzu neuvádějí. Dohledej ji na https://attack.mitre.org/ podle slova *phishing* a zapiš si ji včetně taktiky.
