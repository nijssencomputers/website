#!/usr/bin/env python3
"""Render the existing 16 public pages. Python 3.9+, no third-party dependencies."""
from pathlib import Path
from string import Template
from html import escape
import argparse
import datetime
import json
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://www.nijssencomputers.nl'
VERSION = '20261206-whatsapp'
TOWN_ORDER = ('Leidschendam', 'Voorburg', 'Voorschoten')
SERVICE_ORDER = (
    ('computerhulp-aan-huis', 'Computerhulp aan huis'),
    ('computer-laptop-reparatie', 'Computer- en laptopreparatie'),
    ('laptop-traag', 'Laptop traag'),
    ('virus-verwijderen', 'Virus verwijderen'),
    ('wifi-netwerk-hulp', 'Wifi/netwerk hulp'),
    ('printer-hulp', 'Printer hulp'),
    ('spoed-computerhulp', 'Dringende computerhulp'),
    ('mkb-it-beheer', 'Zakelijke IT-ondersteuning'),
)


def public_url(slug):
    """Return the single public, extensionless URL for a page slug."""
    return BASE + ('/' if not slug else '/' + slug)


def _service_label(slug, page):
    for prefix, label in SERVICE_ORDER:
        if slug == prefix or slug.startswith(prefix + '-'):
            return prefix, label
    return None, page.get('kind') or page.get('heading') or slug


def regio_groups(pages=None):
    """Town hubs plus existing city service pages, for the Regio menu."""
    if pages is None:
        pages = json.loads((ROOT / 'src/pages.json').read_text(encoding='utf-8'))
    by_city = {}
    for page in pages:
        city = page.get('city')
        if not city or city == 'Voorschoten':
            continue
        by_city.setdefault(city, []).append(page)
    cities = [city for city in TOWN_ORDER if city in by_city]
    cities.extend(city for city in by_city if city not in cities)
    groups = []
    for city in cities:
        city_pages = by_city[city]
        hub = next((page for page in city_pages if page['slug'] == 'computerhulp-aan-huis-' + city.lower()), city_pages[0])
        ranked = []
        seen = set()
        for prefix, label in SERVICE_ORDER:
            for page in city_pages:
                if page['slug'] in seen:
                    continue
                matched, service_label = _service_label(page['slug'], page)
                if matched == prefix:
                    ranked.append((page['slug'], service_label))
                    seen.add(page['slug'])
        for page in city_pages:
            if page['slug'] not in seen:
                ranked.append((page['slug'], _service_label(page['slug'], page)[1]))
                seen.add(page['slug'])
        groups.append({'city': city, 'hub': hub['slug'], 'services': ranked})
    return groups


def regio_nav_links(pages=None):
    links = [('/#werkgebied', 'Bekijk het hele werkgebied')]
    for group in regio_groups(pages):
        links.append(('/' + group['hub'], group['city']))
        links.extend(('/' + slug, label) for slug, label in group['services'])
    return links


def render_regio_nav(pages=None):
    groups_html = []
    for group in regio_groups(pages):
        key = group['city'].lower()
        services = '\n'.join(
            f'            <li><a href="/{escape(slug, quote=True)}">{escape(label)}</a></li>'
            for slug, label in group['services']
        )
        groups_html.append(
            f'''        <div class="nav-regio-group">
          <div class="nav-regio-heading">
            <a class="nav-regio-hub" href="/{escape(group['hub'], quote=True)}">{escape(group['city'])}</a>
            <button type="button" class="nav-town-toggle" aria-expanded="false" aria-controls="regio-town-{escape(key, quote=True)}" hidden>
              <span class="visually-hidden">Hulppagina's in {escape(group['city'])}</span>
            </button>
          </div>
          <ul class="nav-regio-services" id="regio-town-{escape(key, quote=True)}">
{services}
          </ul>
        </div>'''
        )
    return (
        '        <div class="nav-item nav-regio">\n'
        '          <a class="nav-regio-fallback" href="/#werkgebied">Regio</a>\n'
        '          <button type="button" class="nav-regio-toggle" aria-expanded="false" aria-controls="regio-menu" hidden>Regio</button>\n'
        '          <div class="nav-regio-menu" id="regio-menu">\n'
        '            <a class="nav-regio-overview" href="/#werkgebied">Bekijk het hele werkgebied</a>\n'
        + '\n'.join(groups_html) + '\n'
        '          </div>\n'
        '        </div>'
    )


WHATSAPP_URL = 'https://wa.me/31624382361'
PHONE_URL = 'tel:+316' + '2438' + '2361'
PHONE_TEXT = '06 24382361'
MAIL_URL = 'mailto:info@nijssencomputers.nl'
CONTACT_WHY = 'Ik werk alleen. Ben ik bij een klant aan het werk, dan kan ik de telefoon niet opnemen. Op een bericht reageer ik zodra ik kan.'


def icon(name, size=24):
    """Reference to the shared SVG sprite in src/layout.html (decorative)."""
    return f'<svg class="icon" width="{size}" height="{size}" aria-hidden="true" focusable="false"><use href="#i-{name}"/></svg>'


def render_hero_contact(indent='      '):
    """WhatsApp first, e-mail next to it, the telephone number large but last."""
    return (
        f'{indent}<div class="hero-actions">\n'
        f'{indent}  <a href="{WHATSAPP_URL}" class="cta-button cta-whatsapp">{icon("whatsapp")}<span>Stuur een WhatsApp</span></a>\n'
        f'{indent}  <!--email_off--><a href="{MAIL_URL}" class="cta-button cta-mail">{icon("mail")}<span>Stuur een e-mail</span></a><!--/email_off-->\n'
        f'{indent}</div>\n'
        f'{indent}<p class="hero-call"><span class="hero-call-label">Bellen kan ook</span> <a href="{PHONE_URL}" class="phone-link">{icon("phone")}<strong>{PHONE_TEXT}</strong></a></p>'
    )


def render_contact(heading, intro, eyebrow=''):
    """The one contact block of every page: WhatsApp, e-mail, then telephone."""
    eyebrow_html = f'<p class="eyebrow">{escape(eyebrow)}</p>' if eyebrow else ''
    return f'''    <section class="section-block contact-section" id="contact">
      <div class="contact-intro">
        <div class="contact-avatar"><img src="/jeroen-210.webp" alt="" width="210" height="238" loading="lazy" decoding="async"></div>
        {eyebrow_html}<h2>{escape(heading)}</h2>
        <p>{escape(intro)}</p>
        <p class="contact-why">{escape(CONTACT_WHY)}</p>
      </div>
      <div class="contact-options">
        <a href="{WHATSAPP_URL}" class="cta-button cta-whatsapp contact-row">{icon("whatsapp", 28)}<span class="row-text"><strong>Stuur een WhatsApp</strong> <span>Mijn voorkeur · {PHONE_TEXT}</span></span></a>
        <p class="contact-email"><!--email_off--><a href="{MAIL_URL}" class="contact-row">{icon("mail", 28)}<span class="row-text"><strong>Stuur een e-mail</strong> <span>info@nijssencomputers.nl</span></span></a><!--/email_off--></p>
        <a href="{PHONE_URL}" class="cta-button cta-phone contact-row">{icon("phone", 28)}<span class="row-text"><strong>{PHONE_TEXT}</strong> <span>Bellen kan ook. Neem ik niet op, dan ben ik bij een klant.</span></span></a>
      </div>
    </section>'''


CONTACT = render_contact(
    'Contact met Jeroen',
    'Stuur het liefst een WhatsApp of e-mail. Vertel kort wat er speelt en in welke plaats u hulp zoekt. Een foto van het scherm of de foutmelding mag erbij.',
)
CONTACT_HOME = render_contact(
    'Stuur mij een bericht, ik kom langs.',
    'Vertel kort wat er aan de hand is. Dan spreken we af wanneer ik langskom.',
    eyebrow='Zullen we het oplossen?',
)


def data_for(page):
    url = public_url(page['slug'])
    business = {
        '@type': 'LocalBusiness', '@id': BASE + '/#bedrijf',
        'name': 'Nijssen Computers', 'url': BASE + '/',
        'description': 'Computerhulp en IT-ondersteuning voor particulieren en bedrijven. Apple, Windows en Linux.',
        'telephone': '+31624382361', 'email': 'info@nijssencomputers.nl',
        'founder': {'@type': 'Person', 'name': 'Jeroen Nijssen'}, 'foundingDate': '2008',
        'image': BASE + '/jeroen.png',
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Leidschendam', 'addressCountry': 'NL'},
        'areaServed': ['Leidschendam', 'Voorburg']
    }
    if not page['slug']:
        business.pop('address', None)
    graph = [business,
        {'@type': 'WebSite', '@id': BASE+'/#website', 'name': 'Nijssen Computers', 'url': BASE+'/', 'publisher': {'@id': BASE+'/#bedrijf'}, 'inLanguage': 'nl-NL'},
        {'@type': 'WebPage', '@id': url+'#webpagina', 'url': url, 'name': page.get('name', page['title']), 'description': page['description'], 'inLanguage': 'nl-NL', 'isPartOf': {'@id': BASE+'/#website'}, 'about': {'@id': BASE+'/#bedrijf'}}]
    if page.get('kind'):
        service = {'@type': 'Service', '@id': url+'#dienst', 'name': page['kind'], 'provider': {'@id': BASE+'/#bedrijf'}, 'url': url}
        served = page.get('areaServed') or page.get('city')
        if served:
            service['areaServed'] = served
        graph.append(service)
    if page.get('faq'):
        graph.append({
            '@type': 'FAQPage',
            '@id': url + '#faq',
            'url': url,
            'inLanguage': 'nl-NL',
            'mainEntity': [{
                '@type': 'Question',
                'name': question,
                'acceptedAnswer': {'@type': 'Answer', 'text': answer}
            } for question, answer in page['faq']]
        })
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c')


# The three existing homepage quotes. Do not invent extra reviews.
CUSTOMER_QUOTES = (
    ('“Jeroen biedt een ontzettend goede en snelle service. Altijd een vriendelijke lach en denkt goed mee. Al meer dan 15 jaar leunen wij op zijn expertise! Wij willen geen ander meer!”', 'Metselbedrijf Zwaan'),
    ('“Mijn laptop gaf een raar ratelend geluid. Jeroen heeft hem compleet nagekeken, bleek enorm stoffig. Een complete schoonmaak gehad en kon hem de volgende dag alweer ophalen.”', 'Robin Swenne'),
    ('“Fijne en razend snelle service! Mijn laptop was gecrashed (thee), binnen 24 uur was ik weer up en running. Jeroen heeft een nieuwe laptop geregeld en al mijn gegevens teruggevonden.”', 'Mireille van den Dop'),
)


def render_faq(page):
    items = '\n'.join(
        f'      <h3>{escape(question)}</h3>\n      <p>{escape(answer)}</p>'
        for question, answer in page['faq']
    )
    return f'''    <section class="section-block article-section" id="veelgestelde-vragen">
      <h2>Veelgestelde vragen</h2>
{items}
    </section>'''


def render_quotes(page=None):
    selected = CUSTOMER_QUOTES
    heading = 'Algemene klantreacties'
    intro = 'Deze reacties komen van de bestaande website. Het zijn algemene klantervaringen, geen aparte printerbeoordelingen.'
    if isinstance(page, dict) and isinstance(page.get('quotes'), list):
        wanted = set(page['quotes'])
        selected = tuple(item for item in CUSTOMER_QUOTES if item[1] in wanted)
        heading = page.get('quotes_heading') or 'Klantreactie'
        intro = page.get('quotes_intro') or 'Deze reactie komt van de bestaande website.'
    cards = ''.join(
        f'<blockquote class="review-card"><p>{escape(quote)}</p><footer>{escape(name)}</footer></blockquote>'
        for quote, name in selected
    )
    return f'''    <section class="section-block article-section" id="klantreacties">
      <h2>{escape(heading)}</h2>
      <p>{escape(intro)}</p>
      <div class="reviews-grid">{cards}</div>
    </section>'''


def render_body(page):
    parts = [f'''    <nav class="breadcrumb" aria-label="U bent hier"><a href="/">Startpagina</a><span aria-hidden="true">/</span><span>{escape(page.get('crumb') or page['heading'])}</span></nav>
    <section class="hero">
      <div class="hero-copy">
        <h1>{escape(page['heading'])}</h1>
        <p class="tagline">{escape(page['intro'])}</p>
{render_hero_contact('        ')}
        <p class="hero-note">{escape(page['note'])}</p>
      </div>
      <figure class="hero-portrait hero-side"><div class="portrait-frame"><img src="/jeroen-420.webp" alt="Jeroen Nijssen" width="420" height="476" loading="lazy" decoding="async"></div></figure>
    </section>''']
    for heading, content in page['sections']:
        parts.append(f'    <section class="section-block article-section">\n      <h2>{escape(heading)}</h2>\n      {content}\n    </section>')
    if page.get('faq'):
        parts.append(render_faq(page))
    if page.get('quotes'):
        parts.append(render_quotes(page))
    parts.append(CONTACT)
    if page.get('city') != 'Voorschoten':
        parts.append(render_mobile_contact())
    return '\n\n'.join(parts)


def render_mobile_contact():
    # Fixed bar on small screens: WhatsApp first, calling stays one tap away.
    # Retained Voorschoten pages do not get this bar.
    return (
        '    <div class="mobile-contact" role="group" aria-label="Direct contact">'
        f'<a class="cta-button cta-whatsapp" href="{WHATSAPP_URL}">{icon("whatsapp")}<span>WhatsApp</span></a>'
        f'<a class="cta-button cta-phone mobile-call" href="{PHONE_URL}"><span>Bel <span class="nowrap">{PHONE_TEXT}</span></span></a>'
        '</div>'
    )


def render_404_body():
    return '''    <nav class="breadcrumb" aria-label="U bent hier"><a href="/">Startpagina</a><span aria-hidden="true">/</span><span>Pagina niet gevonden</span></nav>
    <section class="hero">
      <div class="hero-copy">
        <h1>Deze pagina bestaat niet (meer)</h1>
        <p class="tagline">De pagina die u zoekt is niet beschikbaar. Ga naar de homepage of kies een onderwerp.</p>
      </div>
    </section>
    <section class="section-block article-section" id="contact">
      <h2>Verder op weg</h2>
      <p><a href="/">Naar de homepage</a> · <a href="/contact">Contact opnemen</a></p>
      <p><a href="/computerhulp-aan-huis-leidschendam">Computerhulp aan huis</a> · <a href="/computer-laptop-reparatie-leidschendam-voorburg">Computer- en laptopreparatie</a> · <a href="/wifi-netwerk-hulp-leidschendam">Wifi/netwerk hulp</a> · <a href="/mkb-it-beheer-leidschendam-voorburg">Zakelijke IT-ondersteuning</a></p>
    </section>'''


def head_text(filename):
    """Return the committed content of a file, or None when it is not in HEAD."""
    result = subprocess.run(
        ['git', 'show', 'HEAD:' + filename],
        cwd=ROOT, capture_output=True, text=True,
    )
    return result.stdout if result.returncode == 0 else None


def generated_lastmod(filename, generated_text=None):
    """Return the date this page last changed.

    A page whose generated output differs from the committed version changes in the
    upcoming commit, so its lastmod is today (UTC) and the sitemap is already correct
    in that same commit. An unchanged page keeps the date of the last commit that
    touched this exact file. The result is stable when the build runs more than once.
    """
    if generated_text is not None and head_text(filename) != generated_text:
        return datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    result = subprocess.run(
        ['git', 'log', '-1', '--format=%cs', '--', filename],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    return result.stdout.strip() or None


def annotate_contact_buttons(html, slug):
    """Use a finite generated allowlist, not client-controlled paths or URLs."""
    import re
    counts = {}
    buttons = []

    def annotate(match):
        tag = match.group(0)
        href = re.search(r'\bhref="([^"]+)"', tag)
        if not href:
            return tag
        value = href.group(1)
        method = 'bel' if value.startswith('tel:') else 'whatsapp' if value.startswith('https://wa.me/') else None
        if not method:
            return tag
        counts[method] = counts.get(method, 0) + 1
        button = f'{method}-{slug or "homepage"}-{counts[method]}'
        buttons.append(button)
        return tag[:-1] + f' data-contact-button="{button}">'

    return re.sub(r'<a\b[^>]*>', annotate, html), buttons


def outputs():
    template = Template((ROOT/'src/layout.html').read_text(encoding='utf-8'))
    pages = json.loads((ROOT/'src/pages.json').read_text(encoding='utf-8'))
    content_pages = list(pages)
    pages.insert(0, {'slug': '', 'title': 'Computer expert Leidschendam | App of bel Jeroen: 06 24382361',
        'name': 'Computer expert Leidschendam | Bel Jeroen: 06 24382361',
        'description': 'U appt, ik kom langs. Computerhulp voor particulieren en klein mkb in Leidschendam en Voorburg. Sinds 2008. Particulier €60 per uur. App of bel 06 24382361.'})
    regio_nav = render_regio_nav(content_pages)
    result = {}
    for page in pages:
        home = not page['slug']
        if home:
            body = (ROOT/'src/home.html').read_text(encoding='utf-8').rstrip()
            body = (body.replace('{{HERO_CONTACT}}', render_hero_contact('        '))
                    .replace('{{CONTACT_HOME}}', CONTACT_HOME)
                    .replace('{{MOBILE_CONTACT}}', render_mobile_contact()))
        else:
            body = render_body(page)
        related = ''
        if home:
            related = (
                '      <p class="seo-footer-links">Computerhulp in '
                '<a href="/computerhulp-aan-huis-leidschendam">Leidschendam</a>'
                '<span>·</span>'
                '<a href="/computerhulp-aan-huis-voorburg">Voorburg</a>'
                '<span>·</span>'

                '<a href="/computer-laptop-reparatie-leidschendam-voorburg">Computer- en laptopreparatie</a></p>\n'
            )
        if page.get('related'):
            # Related links are rendered inside the shared site footer. Keep the
            # existing town pages available, but remove their navigation links.
            related = [(slug, label) for slug, label in page['related']
                       if 'voorschoten' not in slug.lower()]
            already = {slug for slug, _label in related}
            if page['slug'] not in ('computer-laptop-reparatie-leidschendam-voorburg', 'contact') and 'computer-laptop-reparatie-leidschendam-voorburg' not in already:
                related.append(('computer-laptop-reparatie-leidschendam-voorburg', 'Computer- en laptopreparatie'))
            links = ''.join(f'<a href="{escape(public_url(slug).removeprefix(BASE), quote=True)}">{escape(label)}</a>' for slug, label in related)
            related = f'      <div class="related"><p>Verder lezen</p><nav class="related-links" aria-label="Gerelateerde informatie">{links}</nav></div>'
        name = 'index.html' if home else page['slug']+'.html'
        result[name] = template.substitute(title=escape(page['title'], quote=True), description=escape(page['description'], quote=True),
            canonical=BASE+('/' if home else '/'+page['slug']),
            canonical_tag=f'<link rel="canonical" href="{BASE+('/' if home else '/'+page['slug'])}">',
            og_url_tag=f'<meta property="og:url" content="{BASE+('/' if home else '/'+page['slug'])}">',
            robots_tag='', version=VERSION, body_class='homepage' if home else 'detailpage no-bar' if page.get('city') == 'Voorschoten' else 'detailpage',
            structured_data=data_for(page), structured_data_script=f'<script type="application/ld+json">{data_for(page)}</script>', body=body, related=related, regio_nav=regio_nav)
        if home:
            # Keep existing town pages, but never link Voorschoten from the homepage.
            import re
            result[name] = re.sub(r'^.*<a href="/[^"\n]*voorschoten[^"\n]*">.*</a>\n', '', result[name], flags=re.M)
    not_found_body = render_404_body() + '\n' + render_mobile_contact()
    result['404.html'] = template.substitute(
        title='Pagina niet gevonden | Nijssen Computers',
        description='Deze pagina bestaat niet (meer). Ga naar de homepage of neem contact op met Nijssen Computers.',
        canonical='', canonical_tag='', og_url_tag='', robots_tag='<meta name="robots" content="noindex">',
        version=VERSION, body_class='detailpage', structured_data='', structured_data_script='', body=not_found_body,
        related='', regio_nav=regio_nav
    )
    buttons = []
    for name in list(result):
        if name.endswith('.html'):
            slug = '' if name == 'index.html' else name.removesuffix('.html')
            result[name], page_buttons = annotate_contact_buttons(result[name], slug)
            buttons.extend(page_buttons)
    result['contact-buttons.js'] = '// Generated finite allowlist; no visitor data.\nexport const BUTTONS = ' + json.dumps(buttons) + ';\n'
    urls = [public_url(p['slug']) for p in pages]
    sitemap_urls = []
    for page, url in zip(pages, urls):
        filename = 'index.html' if not page['slug'] else page['slug'] + '.html'
        date = None if not page['slug'] else generated_lastmod(filename, result[filename])
        lastmod = f'<lastmod>{escape(date)}</lastmod>' if date else ''
        sitemap_urls.append(f'  <url><loc>{escape(url)}</loc>{lastmod}</url>\n')
    result['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(sitemap_urls) + '</urlset>\n'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if committed HTML differs from the shared source.')
    parser.add_argument('--deploy', type=Path, help='Copy only public files plus existing image/terms into a new directory.')
    args = parser.parse_args()
    generated = outputs()
    if args.check:
        stale = [p for p, text in generated.items() if not (ROOT/p).exists() or (ROOT/p).read_text(encoding='utf-8') != text]
        if stale:
            print('Run python3 tools/build.py. Stale: '+', '.join(stale), file=sys.stderr)
            return 1
    else:
        for name, text in generated.items(): (ROOT/name).write_text(text, encoding='utf-8')
    if args.deploy:
        target = args.deploy.resolve()
        if target.exists():
            parser.error('Deployment directory must not already exist; this prevents accidental overwrites.')
        # niet weghalen: Google Search Console-eigenaar
        assets = ['_routes.json', 'google22a1454cad6f674b.html', '_redirects', 'style.css', 'nav.js', 'analytics-events.js', 'robots.txt', '.htaccess', 'jeroen.png', 'jeroen-720.png',
                  'jeroen-210.webp', 'jeroen-300.webp', 'jeroen-420.webp', 'jeroen-510.webp', 'jeroen-630.webp', 'jeroen-720.webp', 'jeroen-960.webp',
                  '_files/ugd/a467e1_485c7f11207647e3a05afcf4b5a87758.pdf']
        missing = [p for p in assets if not (ROOT/p).is_file()]
        if missing:
            parser.error('Unchanged assets must be present in the original checkout: '+', '.join(missing))
        target.mkdir(parents=True)
        for name in list(generated)+assets:
            (target/name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT/name, target/name)
        print('Public files only: '+str(target))
    print(f"OK: {len(generated)-2} HTML pages plus 404; shared header, metadata and footer; sitemap.")
    return 0

if __name__ == '__main__': raise SystemExit(main())
