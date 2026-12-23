# SC-200 za měsíc

Kryštofe, tady máš celý kurz ke zkoušce Microsoft Security Operations Analyst. Začíná od nuly a vede tě den po dni od 24. 12. 2026 do 25. 1. 2027.

## Čím začít

1. **Osnova a lekce:** otevři `Kurz-SC-200.pdf` nebo `Kurz-SC-200.html`. Obsah je stejný, HTML má navíc animace a odškrtávání. Hned za obsahem je plán na měsíc, v něm si projdi **Co zařídit hned**.
2. **Hra:** `Hra-SC-200.html` má kvízy, mise, pískoviště KQL a režim Zkouška.
3. **Laby:** začni v [labs/README.md](labs/README.md). První přijdou na řadu 30. 12.

## Offline

Zkopíruj si celou složku do počítače a na soubory poklepej. HTML se otevře v prohlížeči. Internet potřebuješ jen na odkazy, online varianty úkolů a lab 13.

## Záloha postupu ve hře

Postup žije jen v prohlížeči, kde hraješ. Jednou týdně otevři **Nastavení > Export postupu > Stáhnout soubor**. Zpět ho dostaneš přes **Import postupu**. Odškrtnuté lekce v HTML kurzu export nezahrnuje.

## Nové sestavení

Po úpravě textů spusť `node tools/build.js` (HTML a PDF; potřebuje Chrome), po úpravě hry `python3 tools/build_game.py` (cesty počítají s umístěním `/workspace/sc200-kurz`).

## Co není ověřené

- **Živý portál.** Postupy v Defenderu, Sentinelu a Azure vycházejí z dokumentace Microsoftu stažené 23. 12. 2026. Nabídky se můžou lišit.
- **Dotazy online.** Dotazy z řešení labů proběhly v offline enginu, kromě bloků `kql online`. V Azure Data Exploreru jsme je nezkoušeli.
- **Cena a volný termín zkoušky.** Zjisti je při registraci.
- **Obsah Tutorials Dojo.** Může odpovídat starší osnově.

Podrobnosti a rozpory ve zdrojích najdeš po lekcích v `research/review/`. O tom, jestli jít 25. 1., rozhodni podle zkoušek nanečisto. Úspěch ti kurz zaručit nemůže.
