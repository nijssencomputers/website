# Nijssen Computers — statische website

De website behoudt de bestaande 16 publieke pagina's. De homepage is zelfstandig bruikbaar; hulpvragen en werkgebied zijn geen klikbare kaarten. Alle pagina's hebben dezelfde kop en hetzelfde Nederlandstalige menu. HTML, CSS en twee kleine scripts zijn voldoende op de webhost; Python is daar niet nodig.

## Bewerken

Bronbestanden:

- `src/home.html`: inhoud van de homepage.
- `src/pages.json`: inhoud van de bestaande vervolgpagina's.
- `src/layout.html`: gedeelde kop, menu, metadata en voettekst.
- `style.css`: vormgeving, één ontwerp voor alle pagina's (december 2026). Contactvolgorde overal: WhatsApp, e-mail, telefoon; zie `AGENTS.md`.
- `tools/build.py`: bevat ook het gedeelde contactblok, de contactknoppen in de kop en de mobiele contactbalk.
- `nav.js`: alleen het mobiele menu.
- `analytics-events.js`: uitsluitend anonieme dag/knop-telling voor bellen en WhatsApp (per pagina: `-1` kop, `-2` contactblok, `-3` mobiele balk; e-mail wordt niet geteld); een klik is geen bevestigde aanvraag. Zie `docs/cookieloos-meten.md` voor beheer, privé-export en de verplichte controles vóór live.

Na een wijziging, vanuit de repository:

```sh
python3 tools/build.py
python3 tools/build.py --check
python3 tools/check.py
```

Dit vereist Python 3.9 of hoger en geen extra Python-pakketten. De geproduceerde HTML blijft in de repository staan. De webhost heeft geen build-stap nodig.

De `lastmod` per pagina in `sitemap.xml` gaat automatisch mee: een pagina die in deze commit verandert krijgt de datum van vandaag (UTC), een ongewijzigde pagina houdt de datum van de laatste commit die dat bestand raakte. De homepage houdt bewust geen `lastmod`. Zo hoeft er geen tweede commit aan te pas te komen om de sitemap kloppend te maken.

## Lokaal bekijken en testen

```sh
python3 tools/serve.py
```

Open de getoonde lokale URL. Dit is een eenvoudige previewserver; hij test geen Apache-redirects.

Browsertests vereisen afzonderlijk Playwright en Chromium. Installatie van testgereedschap is niet nodig voor de website zelf. Gebruik een lokaal testadres, nooit een echte klantsessie:

```sh
python3 tests/browser_checks.py --base http://127.0.0.1:8765 --output /tmp/nijssen-browser-results
python3 tests/http_checks.py --base http://127.0.0.1:8765
```

De tweede test vereist een echte lokale Apache-server met deze `.htaccess`. De browsertest blokkeert externe analytics en gebruikt expliciet gelabelde testafbeeldingen. `--in-memory` kan HTML/CSS/JS-layout testen zonder browsernavigatie; HTTP moet dan apart worden getest. `--chromium /pad/naar/chromium` kiest een aanwezig Chromium-programma.

## Publieke uploadmap maken

Pas het wijzigingspakket eerst toe op de bestaande checkout. Behoud `jeroen.png` en de bestaande PDF in `_files/ugd/`; deze ongewijzigde binaire bestanden zitten niet in het wijzigingspakket.

```sh
python3 tools/build.py --check
python3 tools/build.py --deploy ../website-publicatie
```

De doelmap moet nog niet bestaan. Zij bevat alle 16 HTML-pagina's, CSS, scripts, sitemap, robots.txt, `.htaccess`, de foto en voorwaarden. Upload alleen de inhoud van die map via de bestaande veilige publicatiemethode. Neem `.htaccess` mee. Wis niet zomaar andere bestanden van de host.

Bronmappen, audits, tests en back-ups mogen niet naar de publieke webroot. De Apache-configuratie is bedoeld voor een website in de domeinroot. HTTPS, voorkeursdomein en Cloudflare-instellingen blijven onder de bestaande hostingconfiguratie; deze worden hier niet geraden of gewijzigd.

## Google Search Console

niet weghalen: Google Search Console-eigenaar

`google22a1454cad6f674b.html` moet in de root van iedere publicatie blijven staan. Het bestand bevat uitsluitend de verificatieregel, met een regeleinde; zet er geen HTML of opmerkingen bij. Het is geen inhoudspagina en hoeft niet in de sitemap.

## Controle na publicatie

Controleer op de live site de homepage, mobiele menu, telefoon/WhatsApp/e-mail, zakelijke pagina, foto, logo en voorwaarden. Controleer alle extensionless URL's, redirects en een echte 404. Test Safari op iPhone. Controleer daarna Search Console en eventuele firewallblokkades voor crawlers. Druk voor tests geen echte klantaanvragen door.

Google Analytics wordt niet geladen. Cookieloze Cloudflare Web Analytics en de eigen anonieme dag/knopteller vereisen runtime-instellingen en hostingcontrole vóór activering. Zie `docs/cookieloos-meten.md`. Lokale code/tests bewijzen geen productie-instellingen of AVG-conformiteit.

Lees ook `AGENTS.md` voordat een volgende agent wijzigingen maakt.
