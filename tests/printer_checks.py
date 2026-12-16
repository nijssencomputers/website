#!/usr/bin/env python3
"""Regressie: printerpagina's houden nuttige verschillende inhoud en vaste bedrijfsfeiten."""
from pathlib import Path
from html.parser import HTMLParser
import itertools,json,re,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.build import render_faq
A4_FAQ_PAGES={'computerhulp-aan-huis-leidschendam','computerhulp-aan-huis-voorburg','printer-hulp-voorburg'}
class MainText(HTMLParser):
    def __init__(self):
        super().__init__(); self.main=False;self.skip=0;self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag=='main':self.main=True
        if tag in ('script','style','nav','footer','header'):self.skip+=1
    def handle_endtag(self,tag):
        if tag=='main':self.main=False
        if tag in ('script','style','nav','footer','header'):self.skip-=1
    def handle_data(self,data):
        if self.main and not self.skip:self.text.append(data)
def shingles(text):
    words=re.findall(r'\b\w+\b',text.lower())
    return set(tuple(words[i:i+5]) for i in range(len(words)-4))
def main():
    pages=json.loads((ROOT/'src/pages.json').read_text()); sets={}; result=[]
    expected={'voorburg':('afdrukwachtrij','proefscan','driver-updater'), 'voorschoten':('AirPrint','gastnetwerk','fabrieksreset'), 'leidschendam':('wachtrij','scanner','printersoftware')}
    for city,terms in expected.items():
        slug='printer-hulp-'+city;p=next(p for p in pages if p['slug']==slug)
        h=(ROOT/(slug+'.html')).read_text();parser=MainText();parser.feed(h)
        text=' '.join(parser.text);sets[slug]=shingles(text)
        assert all(t.casefold() in text.casefold() for t in terms),(slug,terms)
        assert all(t in p['intro'] for t in ('€60','half uur','06\u00a02438\u00a02361')),(slug,'leadfeiten')
        assert p['heading']=='Printerhulp in '+p['city']
        assert 'garantie op herstel' not in p['intro']
    for a,b in itertools.combinations(sorted(sets),2):
        percent=100*len(sets[a]&sets[b])/min(len(sets[a]),len(sets[b]))
        # This is an anti-copy guard, not a ranking target or a word quota.
        assert percent<50,(a,b,percent)
        result.append({'a':a,'b':b,'smaller_set_overlap_pct':round(percent,2),'jaccard_pct':round(100*len(sets[a]&sets[b])/len(sets[a]|sets[b]),2)})
    # December 2026 redesign (WhatsApp first): layout, homepage source and the shared
    # contact blocks changed; the text of the 18 detail pages did not. Guard exactly that.
    baseline='f06c3efdf4c78cc3c8c61793bc7c9cb5df11a18f'
    def at_baseline(name):
        return subprocess.check_output(['git','show',baseline+':'+name],cwd=ROOT)
    # A4 explicitly adds only FAQs on these three pages. Keep every other field
    # and page exactly equal to the pre-redesign copy. faq_checks.py checks the
    # new source text, visible content and JSON-LD independently.
    preserved=[]
    for page in pages:
        copy=dict(page)
        if page['slug'] in A4_FAQ_PAGES:
            assert 4<=len(copy.pop('faq'))<=5, ('A4 FAQ count',page['slug'])
        preserved.append(copy)
    assert preserved==json.loads(at_baseline('src/pages.json')), 'Only the three approved A4 FAQ additions may change detail page copy'
    for name in ['nav.js','analytics-events.js','jeroen.png','jeroen-720.png','.htaccess','_redirects','_routes.json','robots.txt','functions/api/contact-count.js']:
        assert (ROOT/name).read_bytes()==at_baseline(name),('onbedoelde wijziging buiten herontwerp',name)
    # Rendered detail pages: everything except the contact actions is equal to the baseline.
    def article(html):
        match=re.search(r'<main\b[^>]*>(.*?)</main>',html,re.S)
        assert match is not None,'main ontbreekt'
        text=match.group(1)
        text=re.sub(r' data-contact-button="[^"]+"','',text)
        text=re.sub(r'<section class="section-block contact-section" id="contact">.*?</section>','',text,flags=re.S)
        text=re.sub(r'<div class="hero-actions">.*?</div>','',text,flags=re.S)
        text=re.sub(r'<p class="hero-call">.*?</p>','',text,flags=re.S)
        text=re.sub(r'<figure class="hero-portrait hero-side">.*?</figure>','',text,flags=re.S)
        text=re.sub(r'<a class="mobile-call detail-call[^\n]+</a>|<div class="mobile-contact"[^\n]+</div>','',text)
        text=re.sub(r'<div class="hero-copy">|</div>(?=\s*</section>)','',text)
        return re.sub(r'\s+',' ',text).strip()
    def head(html):
        match=re.search(r'<head>(.*?)</head>',html,re.S)
        return re.sub(r'\?v=[^"]+','',match.group(1))
    for page in pages:
        name=page['slug']+'.html'
        before=at_baseline(name).decode(); current=(ROOT/name).read_text()
        if page['slug'] in A4_FAQ_PAGES:
            faq_html=render_faq(page)
            assert current.count(faq_html)==1, ('A4 FAQ exact eenmaal zichtbaar',name)
            assert article(current.replace(faq_html,''))==article(before),('bestaande pagina-inhoud gewijzigd buiten A4 FAQ',name)
            def without_faq_schema(html):
                def replace(match):
                    graph=json.loads(match.group(1))
                    graph['@graph']=[node for node in graph['@graph'] if node.get('@type')!='FAQPage']
                    return '<script type="application/ld+json">'+json.dumps(graph,ensure_ascii=False).replace('<','\\u003c')+'</script>'
                return re.sub(r'<script type="application/ld\+json">(.*?)</script>',replace,html,flags=re.S)
            assert head(without_faq_schema(current))==head(before),('head gewijzigd buiten A4 FAQ-schema',name)
        else:
            assert article(current)==article(before),('bestaande pagina-inhoud gewijzigd',name)
            assert head(current)==head(before),('head gewijzigd',name)
    for name in ['index.html','404.html']:
        expected_head = head(at_baseline(name).decode())
        if name == 'index.html':
            # Approved homepage metadata, including WebPage.name; preserve the
            # full-head comparison and every other historical invariant.
            old_title = 'Computer expert Leidschendam | Bel Jeroen: 06 24382361'
            new_title = 'Computer expert Leidschendam | App of bel Jeroen: 06 24382361'
            old_description = 'U belt, ik kom langs. Computerhulp voor particulieren en kleine bedrijven in Leidschendam en Voorburg. Sinds 2008. Particulier €60 per uur. Bel 06 24382361.'
            new_description = 'U appt, ik kom langs. Computerhulp voor particulieren en klein mkb in Leidschendam en Voorburg. Sinds 2008. Particulier €60 per uur. App of bel 06 24382361.'
            for old, new in [
                ('<title>'+old_title+'</title>', '<title>'+new_title+'</title>'),
                ('<meta name="description" content="'+old_description+'">', '<meta name="description" content="'+new_description+'">'),
                ('<meta property="og:title" content="'+old_title+'">', '<meta property="og:title" content="'+new_title+'">'),
                ('<meta property="og:description" content="'+old_description+'">', '<meta property="og:description" content="'+new_description+'">'),
                ('"name": "'+old_title+'"', '"name": "'+new_title+'"'),
                ('"description": "'+old_description+'"', '"description": "'+new_description+'"'),
            ]:
                assert expected_head.count(old) == 1, ('verwachte homepage-headwaarde ontbreekt', old)
                expected_head = expected_head.replace(old, new, 1)
        assert head((ROOT/name).read_text())==expected_head,('head gewijzigd',name)
    print(json.dumps({'passed':True,'pairs':result,'detail_copy_and_shared_assets_unchanged':True},indent=2))
if __name__=='__main__':main()
