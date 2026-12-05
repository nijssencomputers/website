# Bouwbewijs — aangevuld 5 december 2026, 00:15 UTC

## Vervolgcontrole opdracht 34067

- Bestaande PR aangevuld; alleen de contactteller heeft nog een Function/route. Web Analytics laat de Pages-schakelaar de beacon injecteren. Hosting, stagingbinding en providerlogging blijven bij Madelief; PR blijft draft tot het bericht ‘staging klaar’.
- Build/check/privacy/printer groen, 8/8 Node-tests en Functions-compile groen. De vier alinea’s over website/cookies/statistieken zijn letterlijk gelijk in beheeruitleg en privacybron; een test bewaakt dit.
- Echte lokale D1: 40 parallelle klikken, totaal 86→126, nul verloren. Browser op echte lokale Pages/D1: 40 desktop/mobielpagina-cases, 186 geldige POSTs met 204, nul cookies/browseropslag/JavaScript-fouten. Dit bewijst lokale werking, niet actieve staging.
- Twaalf browserfoutcases: offline, verbroken verbinding, 503, 429, synchroon geworpen fout en een openblijvend verzoek, elk desktop en mobiel. De navigatie loopt door, geen preventDefault vanuit de teller, nul ongehanteerde promises/paginafouten. Test vervangt de contactbestemming tijdelijk door een hash om echte standaardnavigatie te bewijzen zonder telefoon/WhatsApp te openen.
- Bestaande regressie: 140 normale, 60 tekstvergrotingscases en 20 pagina’s zonder JavaScript geslaagd. Deze layouttest gebruikt benoemde afbeeldingsfixtures; de aanvullende 40 privacycases laden echte afbeeldingen.
- Onderzoek oorspronkelijke `Network connection lost.`: eerdere werknotitie plaatst twee ProxyWorker-meldingen in de uitvoer bij het stoppen van de lokale server op poort 18793, na een geslaagde paralleltest. Er is geen tijdstempel van de fout zelf en geen sluitend causaal bewijs. Drie gecontroleerde stopvarianten op aparte lokale testserver (SIGINT met onvolledige POST, workerstop, workerstop tijdens 80 POSTs) reproduceren de exacte melding niet. Lokale teardown is daarom een aannemelijke verklaring, geen bewezen oorzaak of bewijs van een productiestoring. Code vangt zowel afgewezen als synchroon mislukte tellingen af; ontbrekende/niet-Element klikdoelen zijn eveneens veilig.
- Ruwe bewijsbestanden bij de kaart: nijssen-counter-integration-34055.json (nieuwste lokale herhaling), nijssen-failure-browser-34067.json, nijssen-shutdown-34067.json en regressieresultaat. Geen hostinginstellingen veranderd.

## Hercontrole en reviewaanpassing

Het reviewbesluit op de werkkaart (23:44 UTC) vervangt de eerdere runtimegate: extra web-analytics-Function verwijderd uit herstelbare PR na backup; Cloudflare Web Analytics uitsluitend via Pages-schakelaar door Madelief. De oudere meetresultaten hieronder gelden voor de eerdere bouwstand, niet voor actieve analytics.

Echte automatische PR-deployment db678a9e.website-7y1.pages.dev op commit 77ccd39 gecontroleerd: 40 desktop/mobielcases, 186 kliks, alle contactpogingen verstuurd, geen cookies/Referer-header, lege local/sessionStorage, echte afbeeldingen geladen. Teller stond bewust uit (POST 503), publieke GET 404; dit bewijst geen actieve teller. Googlebewijs byte-identiek. Zeven afwisselende runs per viewport: mobiel laden 103,5→122,2 ms, desktop 109,4→131,4 ms; CLS mobiel 0, desktop maximaal 0,00974349 zowel vóór als na. Geen claim dat dit voldoet aan snelheidseis; extra API-loader is daarom conform review uit de nieuwe code gehaald.

Werkelijke lokale D1 opnieuw getest: 40 parallelle klikken, teller 46→86, 0 verloren. Alleen day/button/count; openbare GET 404. Eerst POST 503 door lokale database-ID mismatch, opgelost met expliciete ID in Wrangler-binding. Generator/check/privacy/printer en zes Node-tests opnieuw groen voor Pages-schakelaarversie. Test van actieve beacon, echte stagingbinding/logging en minimaal 20 desktopruns per variant blijft afhankelijk van hostinginrichting.

## Eerdere bouwmeting (historisch)

Dit is bewijs van PR-bouw, niet van geactiveerde productieanalytics. Geen livegang/merge uitgevoerd. Productieconfiguratie en activeringscontroles blijven reviewgates.

## Uitgevoerd

- Generator --check groen; structurele check: 20 HTML-pagina’s, 844 interne verwijzingen, metadata/JSON-LD/invarianten groen.
- Privacycontract: 20 pagina’s (inclusief 404), 93 vaste knoppen, geen GA/cookies/browseropslag in eigen meetcode.
- Node: 6 tests, 6 geslaagd. Validatie same-origin/type/limiet/allowlist, alleen UTC dag+knop naar SQL, foutgedrag, beacon-runtimegate, geen geblokkeerde contactnavigatie.
- Wrangler Functions build: `Compiled Worker successfully`.
- Werkelijke lokale Pages Function en D1 (geen namaak-API): 40 parallelle klikken veranderden teller van 1 naar 41; nul verloren increments. SELECT levert uitsluitend day/button/count. GET-uitlezen publiek: 404.
- Lokale schone Chromium-contexten, 20 pagina’s × desktop/mobiel = 40 cases: 186 knopklikken; payload alleen knopcode, geen Cookie/Referer-verzoekheader. Alle cases nul cookies en lege localStorage/sessionStorage, afbeeldingen geladen. Web Analytics-runtimegate uit, dus dit bewijst de externe beacon niet.
- Bestaande browserregressie: 140 normale layoutcases, 60 tekstvergrotingscases, 20 pagina’s zonder JS; menu/Regio/toetsenbord/offline-teller/reduced motion geslaagd. Bestaande layouttest gebruikt gelabelde afbeeldingsfixtures, de aanvullende privacytest laadde echte assets.
- CLS-regressie 10 cases: homepage en twee detailpagina’s op 412/1350 px, alle CLS 0; menu-downloadfout opgevangen.
- Bestaand Googlebestand exact gelijk: SHA256 7749d45f949323b192ea025cfa5797a1139f90075e8dcbd87e6fa73aaf34e2a7 vóór en na.
- Printer/inhoudregressie groen; meetattributen en scripts worden voor inhoudvergelijking apart genormaliseerd tegen productiecommit ab4096e. Geen gewijzigde zichtbare homepage-inhoud of stijlen.

## Voor/na en links

Privéproef, thuis/VPN: https://guusje.patatje.net/nijssen-computers-cookieloos-na-34055/

Vorige versie: https://guusje.patatje.net/nijssen-computers-cookieloos-voor-34055/

Beide HTTP 200; klantbinding gecontroleerd. De statische privéproef voert geen Pages Functions uit; alleen lokale Wrangler/D1-test doet dat. De proefkopie heeft mapprefixen voor rootrelatieve assets; bron/produktie-export behoudt rootpaden. Desktop/mobiel vóór-na gecontroleerd: styling, foto en logo zichtbaar, uiterlijk gelijk.

Vijf schone browserruns per variant op privéproef:

| Viewport | Voor mediaan laden | Na mediaan laden | CLS vóór/na |
| --- | --- | --- | --- |
| 390 | 60,7 ms | 47,6 ms | 0 / 0 |
| 1350 | 40,3 ms | 55,2 ms | 0 / 0 |

Desktop is in deze kleine steekproef 14,9 ms trager; geen claim dat snelheid niet slechter is. De actieve externe beacon is niet meegenomen. Herhaal vergelijkbare meting met echte stagingconfiguratie vóór live.

## Werkelijke huidige livecontrole

Via geautoriseerde klantkamer `nijssen-computers`, nieuwe geïsoleerde context: homepage cookieCount 0, localStorage 0, sessionStorage 0. Netwerk: nav.js, style.css, eigen foto, bestaand Wix-logo en Cloudflare email-decode; géén analytics. Eenmalige loadEventEnd 235 ms. Bestaande favicon 404. Dit is de oude productiestand, niet het resultaat van deze PR.

Onafhankelijke HEAD-probe via urllib naar livepagina’s: `HTTP Error 403: Forbidden`. Niet omzeild of herhaald. Volledige onafhankelijke liveheadercontrole dus niet bewezen. Productie-Cloudflare-dashboard toont `Sign in to Cloudflare`; geen wijzigingen gedaan. Hostingreviewer moet actieve beacon, D1-binding, nul cookies inclusief provider, geen identificerende providerlogs en privé-export nog verifiëren. Zie beheerinstructie.

## Herstelde test-/toegangsproblemen

- Eigen browser: `KLANTSLOT: nijssencomputers.nl hoort bij klant Nijssen Computers (nijssen-computers).` Opgelost via de door beheer bevestigde klantkamerroute, niet omzeild.
- Wrangler lokale compatdatum: `This Worker requires compatibility date "2026-12-04", but the newest date supported by this server binary is "2026-10-02".` Testserver draait met ondersteunde datum 2026-10-02.
- Oude testbrowser niet aanwezig: `BrowserType.launch: Executable doesn't exist ...`; bestaande Chromium expliciet opgegeven, tests daarna groen.
- Poort 8793 behoorde aan stemservice: `401 Unauthorized`, `{"fout": "niet gekoppeld"}`. Eigen server op vrije poort 18793, daarna 200/204.
- Teststub retourneerde onbedoeld een functie: `Page.evaluate: Error: offline test`; testinjectie met void-return hersteld.
- Oudere printerbaseline veroorzaakte `AssertionError: Only the five assigned pages may change content`; aangepast naar huidige productie-ab4096e met expliciete meetnormalisatie, inhoudasserties blijven actief.
- Eerste testaanroep vóór schrijven tests: `Could not find 'tests/analytics.test.mjs'`; bestand daarna geschreven en 6 tests groen.
- Extra privacyscript: `AttributeError: 'Page' object has no attribute 'remove_all_listeners'. Did you mean: 'remove_listener'?`; hersteld, 40 cases groen.
- Eerste privébeelden hadden ongeformatteerde HTML en gebroken portret door rootrelatieve previewpaden. Alleen proefkopie gecorrigeerd en beelden opnieuw gemaakt/visueel gecontroleerd.

Ruwe JSON-metingen en desktop/mobielbeelden hangen bij de werkkaart; geen geheimen in bewijs. Terugzetten: vorige deployment/ab4096e; runtimevlaggen uit. Geen data definitief verwijderen.
