# Meten zonder cookies — review vóór live

Aanname: PR-bouw is toegestaan; hostingconfiguratie/activering en productieplaatsing blijven bij de reviewer. Geen account, betaalde dienst of productiegegevens aangemaakt. Niet claimen dat de onderstaande productiecontroles al groen zijn.

## Werking

- Alle 20 inhoudspagina’s inclusief 404 laden twee uitgestelde scripts; het losse Googleverificatiebestand blijft exact gelijk.
- `/api/web-analytics` levert alleen een Cloudflare-beacon als `WEB_ANALYTICS_ENABLED=true` en `CF_WEB_ANALYTICS_TOKEN` geldig zijn. De bestaande accountbeheerder zet het publieke beacon-ID uitsluitend als runtime-instelling, niet in de repo. Geen GA4. Vermijd dubbel laden via automatische Pages-injectie: kies óf deze runtime-route óf automatische injectie en controleer netwerk op één beacon.
- `analytics-events.js` verstuurt een vaste gegenereerde knopcode naar `/api/contact-count`. Geen URL, browser-ID, naam, referrer of timestamp in het verzoek. De browser verstuurt technisch nog IP/UA voor transport; onze code leest/bewaart/logt die niet. Cookies worden door `credentials: omit` niet meegestuurd. De contactlink wordt nooit tegengehouden, ook niet bij fouten.
- Backend accepteert uitsluitend same-origin POST, text/plain, maximaal 128 bytes en een code uit `contact-buttons.js`. Geen uitleesroute of CORS. Queryparameters worden geweigerd. D1 schrijft atomair alleen `(day, button, count)`, dag in UTC. Geen losse eventregels. Totalen zijn klikpogingen, geen unieke bezoekers/gesprekken/aanvragen. Robots/herhaalde kliks kunnen meetellen; geen persoonsgebonden deduplicatie.
- `CONTACT_COUNTER_ENABLED=true` én binding `CONTACT_COUNTS` zijn verplicht. Standaard stopt de teller zonder opslag. Geen console-/requestlogging in code. Providerlogs moeten apart uit: een codecheck bewijst dat niet.

## Installatie door hostingbeheerder na review

1. Gebruik bestaand Cloudflare-account en Pages-project `website`. Controleer gratis limieten en maak geen betaald abonnement aan. Kies bestaande of aparte gratis D1-database; zet D1-binding `CONTACT_COUNTS` op productie. Preview krijgt nooit de productiedatabase en nooit de productiebeacon.
2. Pas `migrations/0001_contact_counts.sql` toe in die database. Voor lokaal bewijs kan `wrangler d1 execute CONTACT_COUNTS --local --file migrations/0001_contact_counts.sql --persist-to <eigen-testmap>`; productie alleen onder beheer.
3. Pages-build blijft `python3 tools/build.py --deploy <nieuwe-outputmap>` met functions-map in repo-root. Controleer in deployment dat Functions gebundeld zijn en `_routes.json` alleen de twee API-routes uitvoert. Een losse statische upload is niet voldoende voor deze endpoints.
4. Controleer Workers/Pages observability, invocation logs, Logpush en eventuele Analytics Engine/HTTP-requestlog-sinks. Geen identificerende requestlogging voor de teller. Leg de feitelijke instellingen vast vóór de runtime-vlag aan gaat. HTTP-verbindingsgegevens voor aflevering/beveiliging bij Cloudflare staan los van onze aggregatie en moeten door beheer beoordeeld zijn.
5. Koppel bestaande Cloudflare Web Analytics-property via de runtime-instellingen; schakel geen bot challenge/cookie-producerende functies in. Zet beide enable-vlaggen pas na controles aan. Deze PR wijzigt geen DNS, beveiligingsinstellingen of logging.
6. Verifieer in schone browser, desktop en mobiel, alle pagina’s inclusief na tel/WhatsApp-test: nul cookies (ook Cloudflare), lege local/sessionStorage, geen Googletracking, alleen Cloudflare-meetverkeer plus eigen teller. Wix levert het bestaande logo; dat is geen analytics. Test zowel ingeschakelde als uitgeschakelde/kapotte teller. Inspecteer werkelijk productiebeacon-verkeer en providerlogs: lokale fixtures bewijzen dit niet.
7. Meet vóór/na CLS en laadtijd op dezelfde route/condities, en maak desktop/mobielbeeld. Publicatie blijft geblokkeerd totdat deze checks aantoonbaar zijn afgerond. Privacytekst beschrijft de beoogde actieve configuratie; publiceer haar samen met die configuratie.

## Privé dagtotalen lezen

Cloudflare-dashboard > D1 > database > console:

```sql
SELECT day, button, count FROM contact_counts ORDER BY day DESC, button;
```

Of via bestaande geautoriseerde beheerlogin (geen openbare export):

```sh
python3 tools/contact_totals.py --database <bevestigde-databasenaam> --from 2026-12-01 --until 2026-12-31
```

Dit hulpprogramma voert uitsluitend SELECT uit en schrijft JSON naar de terminal; nooit credentials opnemen in uitvoer/bestanden. Als een apart API-token gebruikt wordt: uitsluitend database-leesrecht. Accountrechten van een bestaande beheerlogin worden niet door dit script beperkt. D1-dashboardgegevens/export blijven afgeschermd door Cloudflare-accounttoegang. Geen export in publieke webroot zetten.

## Tests

```sh
python3 tools/build.py --check
python3 tools/check.py
python3 tests/privacy_checks.py
python3 tests/printer_checks.py
node --test tests/analytics.test.mjs
```

Extra lokaal: Wrangler Pages + lokale D1; test echte UPSERT en private read, parallelle kliks, foutstatussen; Playwright schoon opslag/netwerk/knoppen en CLS-vergelijking. Testverkeer niet naar productie sturen.

## Terugzetten

Basis/terugdraaipunt: `ab4096ea74b719cf39aa9bd9689358f1d0b1f6bd` (huidige productie volgens opdracht). Oudere historische rollback: `c3960afadf79d70c016469ab44f8159393548234`.

Vóór merge/live: sluit PR zonder productie-effect. Na plaatsing: zet beide enable-vlaggen uit en herstel de vorige Pages-deployment van de basiscommit; bouw desnoods die commit opnieuw met bestaande generator. Bewaar D1-data privé, verwijder niet onomkeerbaar. Herstel ook bijbehorende privacytekst met vorige deployment. Verifieer daarna echte URL, contactlinks, scripts en browseropslag opnieuw.
