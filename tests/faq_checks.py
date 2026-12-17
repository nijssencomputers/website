#!/usr/bin/env python3
"""A4: visible FAQ pairs equal source and JSON-LD, with narrow additive scope."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASELINE = '9bdd450114c77bf8c15894530152dcb667a1b512'
SLUGS = ('computerhulp-aan-huis-leidschendam', 'computerhulp-aan-huis-voorburg',
         'printer-hulp-voorburg')


class FAQText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active = False
        self.tag = None
        self.text = ''
        self.questions = []
        self.answers = []
        self.sections = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'section' and dict(attrs).get('id') == 'veelgestelde-vragen':
            self.active = True
            self.sections += 1
        if self.active and tag in ('h3', 'p'):
            self.tag = tag
            self.text = ''

    def handle_data(self, data):
        if self.active and self.tag:
            self.text += data

    def handle_endtag(self, tag):
        if self.active and tag == self.tag:
            (self.questions if tag == 'h3' else self.answers).append(self.text)
            self.tag = None
        if tag == 'section':
            self.active = False


def main():
    def baseline(name):
        return subprocess.check_output(['git', 'show', BASELINE + ':' + name], cwd=ROOT)

    pages = json.loads((ROOT / 'src/pages.json').read_text())
    old_pages = json.loads(baseline('src/pages.json'))
    assert len(pages) == len(old_pages)
    results = []
    for page, old in zip(pages, old_pages):
        slug = page['slug']
        if slug not in SLUGS:
            assert page == old, ('unassigned source changed', slug)
            assert (ROOT / (slug + '.html')).read_bytes() == baseline(slug + '.html')
            continue
        preserved = dict(page)
        source = preserved.pop('faq')
        assert preserved == old, ('changed field outside FAQ', slug)
        assert 4 <= len(source) <= 5
        assert len({q for q, _ in source}) == len(source)
        html = (ROOT / (slug + '.html')).read_text()
        parser = FAQText()
        parser.feed(html)
        assert parser.sections == 1
        assert len(parser.questions) == len(parser.answers) == len(source)
        visible = [list(pair) for pair in zip(parser.questions, parser.answers)]
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        assert match is not None, ('missing JSON-LD', slug)
        graph = json.loads(match[1])['@graph']
        faqs = [node for node in graph if node.get('@type') == 'FAQPage']
        assert len(faqs) == 1
        faq = faqs[0]
        assert faq['@id'] == 'https://www.nijssencomputers.nl/' + slug + '#faq'
        schema = [[q['name'], q['acceptedAnswer']['text']] for q in faq['mainEntity']]
        assert source == visible == schema, ('FAQ text is not exactly equal', slug)
        assert not re.search(r'voorschoten|den haag', html, re.I)
        assert any('€60 per uur, afgerekend per half uur' in answer and
                   '€90 per uur ex. btw, afgerekend per uur' in answer for _, answer in source)
        assert any('geen vaste aanrijdtijd' in answer for _, answer in source)
        assert any('geen herstel' in answer for _, answer in source)
        old_html = baseline(slug + '.html').decode()
        # Loading behavior and script/asset references are exactly unchanged.
        for pattern in (r'<script\b[^>]*\bsrc=[^>]+>.*?</script>', r'<link\b[^>]+>',
                        r'<img\b[^>]+>', r'<source\b[^>]+>'):
            assert re.findall(pattern, html, re.S) == re.findall(pattern, old_html, re.S), (slug, pattern)
        results.append({'slug': slug, 'faq_count': len(source), 'exact_visible_source_schema': True})
    for name in ('index.html', 'src/home.html', 'src/layout.html', 'style.css', 'nav.js',
                 'analytics-events.js', 'contact-buttons.js', 'functions/api/contact-count.js'):
        assert (ROOT / name).read_bytes() == baseline(name), ('outside scope', name)
    assert len(results) == 3
    print(json.dumps({'passed': True, 'pages': results,
                      'existing_copy_assets_and_tracking_preserved': True}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
