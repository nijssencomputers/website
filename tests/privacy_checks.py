#!/usr/bin/env python3
"""Privacycontract: alleen cookieloze statistieken, geen Google of browseropslag."""
from pathlib import Path
import re
from html.parser import HTMLParser
ROOT = Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.buttons=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='a' and (a.get('href') or '').startswith(('tel:','https://wa.me/')):
            assert a.get('data-contact-button'), a
            self.buttons.append(a['data-contact-button'])
pages = sorted(p for p in ROOT.glob('*.html') if not p.name.startswith('google'))
buttons=[]
for p in pages:
    s=p.read_text()
    assert '<a href="/privacy">Privacyverklaring</a>' in s,p.name
    assert not re.search(r'<script[^>]+src=["\'][^"\']*(googletagmanager|google-analytics)',s),p.name
    assert "gtag('" not in s,p.name
    assert not re.search(r'<script[^>]+src=["\']/api/',s),p.name
    assert s.count('src="/analytics-events.js?')==1,p.name
    parser=Links(); parser.feed(s); buttons+=parser.buttons
assert len(buttons)==len(set(buttons)), 'button IDs must be unique'
allowlist=(ROOT/'contact-buttons.js').read_text()
assert all('"'+b+'"' in allowlist for b in buttons)
for name in ['analytics-events.js','functions/api/contact-count.js']:
    s=(ROOT/name).read_text()
    assert not re.search(r'localStorage|sessionStorage|document\.cookie|console\.|gtag\(',s),name
client=(ROOT/'analytics-events.js').read_text()
for term in ["credentials: 'omit'","referrerPolicy: 'no-referrer'","keepalive: true","redirect: 'error'"]:
    assert term in client,term
assert 'preventDefault(' not in client
# Keep the public explanation and hosting handover literally aligned.
import json
from html import unescape
privacy=next(p for p in json.loads((ROOT/'src/pages.json').read_text()) if p['slug']=='privacy')
copy=next(body for title,body in privacy['sections'] if title=='Website, cookies en statistieken')
doc=(ROOT/'docs/cookieloos-meten.md').read_text()
for paragraph in re.findall(r'<p>(.*?)</p>',copy):
    assert unescape(re.sub(r'<[^>]+>','',paragraph)) in doc, 'Privacytekst ontbreekt of wijkt af in beheeruitleg'
print(f'PASS privacy: {len(pages)} pagina’s, {len(buttons)} vaste knoppen, geen GA/cookies/browseropslag; Googlebewijs apart behouden.')
