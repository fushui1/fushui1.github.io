"""Validate both output trees together, including case-sensitive paths on macOS."""
from collections import defaultdict
import json
import re
import sys
from urllib.parse import urljoin, urlsplit, unquote
from xml.etree import ElementTree as ET
from lxml import html
from build import ROOT, ORIGIN, STUDIO, EMAIL, WAFFO, APPS, HELP_APPS, language_paths, EXT, LOCALES, path, read

PROJECT = ROOT.parent/'extension-studio/docs'


VERIFICATION = 'googlea03c27d9bdf05ed5.html'


def outputs():
    trees = [(ROOT, '', [VERIFICATION,'index.html','404.html','robots.txt','sitemap.xml','ios','mac','assets']),
             (PROJECT, STUDIO.rstrip('/'), ['.'])]
    for parent, prefix, names in trees:
        for name in names:
            p = parent/name
            for file in (p.rglob('*') if p.is_dir() else [p]):
                if not file.is_file() or file.name.startswith('.'):
                    continue
                assert not file.is_symlink(), file
                key = prefix+'/'+file.relative_to(parent).as_posix().removesuffix('index.html')
                yield key, file


def verify():
    if not __debug__:
        raise RuntimeError('Run without -O')
    files = dict(outputs())
    for prefix in ('/',STUDIO):
        assert files[prefix+VERIFICATION].read_text().strip()=='google-site-verification: '+VERIFICATION
    for prefix in ('/', STUDIO):
        assert 'Sitemap: '+ORIGIN+prefix+'sitemap.xml' in read('robots.txt').splitlines()
    lock = ROOT/'tools/urls.lock'
    frozen = set(lock.read_text().splitlines())
    assert frozen <= files.keys(), sorted(frozen-files.keys())
    assert read('content/extensions.json') == (PROJECT/'catalog.json').read_text(), 'Refresh content/extensions.json'
    urls, pages, alternatives = set(), {}, {}
    incoming = defaultdict(set)
    for key, file in files.items():
        if not (key.endswith('/') or key.endswith('/404.html')):
            continue
        source = file.read_text()
        assert not re.search(r'/Users/|com\.fushui\.|BEGIN PRIVATE|appstoreconnect\.apple|\.xcresult|www\.fushui1\.',source),key
        doc=html.fromstring(source)
        pages[key]=doc
        canon=ORIGIN+key
        indexable='noindex' not in ''.join(doc.xpath('//meta[@name="robots"]/@content'))
        if indexable:
            urls.add(canon)
        if key in ('/',STUDIO):
            assert doc.xpath('//meta[@name="waffo-verify"]/@content')==[WAFFO]
        if key.endswith(('/review/','/demo/','/404.html')) or (key.startswith('/mac/') and '/privacy/' in key):
            assert not indexable,key
        if not key.startswith(STUDIO):
            assert not doc.xpath('//form|//iframe|//script[not(@src) and not(@type="application/ld+json")]'),key
            assert set(doc.xpath('//script/@src')) <= {v for v in doc.xpath('//script/@src') if v.startswith('/assets/search.js?v=')}
            assert set(re.findall(r'[\w.+-]+@[\w.-]+\.\w+',source))=={EMAIL},key
        if indexable or not key.startswith(STUDIO):
            assert len(doc.xpath('//title/text()'))==len(doc.xpath('//h1'))==1,key
            assert doc.xpath('//meta[@name="description"]/@content')[0].strip(),key
            assert doc.xpath('//link[@rel="canonical"]/@href')==[canon],key
            assert doc.xpath('//meta[@property="og:url"]/@content')==[canon],key
            img=doc.xpath('//meta[@property="og:image"]/@content')[0]
            assert img.startswith(ORIGIN+'/') and img[len(ORIGIN):] in files,key
            blocks=doc.xpath('//script[@type="application/ld+json"]/text()')
            assert blocks,key
            for block in blocks:
                data=json.loads(block)
                assert data and 'http://fushui1.github.io' not in block
        langs={a.get('hreflang'):a.get('href') for a in doc.xpath('//link[@hreflang]')}
        if key.startswith(('/ios/','/mac/')):
            os=key.split('/')[1]
            expected_languages=language_paths(os,key.split('/')[2])
            assert set(langs)==set(expected_languages)|{'x-default'} and langs['x-default']==langs['en-US'],key
            assert langs[doc.get('lang')]==canon,key
            assert {a.get('hreflang'):ORIGIN+a.get('href') for a in doc.xpath('//a[@hreflang]')}=={k:v for k,v in langs.items() if k!='x-default'},key
            alternatives[canon]=langs
        for target in doc.xpath('//a/@href|//link/@href|//img/@src|//script/@src'):
            resolved=urlsplit(urljoin(canon,target))
            if resolved.scheme=='mailto':
                assert resolved.path==EMAIL,key
                continue
            assert resolved.scheme=='https',(key,target)
            if resolved.netloc!='fushui1.github.io':
                continue
            route=unquote(resolved.path)
            assert route in files,(key,target)
            if route!=key:
                incoming[route].add(key)
            if resolved.fragment:
                sibling=html.fromstring(files[route].read_text()) if route!=key else doc
                assert unquote(resolved.fragment) in sibling.xpath('//@id'),(key,target)
    for url,links in alternatives.items():
        assert all(alternatives.get(v)==links for v in links.values()),url
    for prefix in ('/','/ios/','/mac/',STUDIO):
        locs=[loc.text for loc in ET.parse(files[prefix+'sitemap.xml']).findall('.//{*}loc')]
        expected={u for u in urls if u.startswith(ORIGIN+prefix)}
        assert len(locs)==len(set(locs)) and set(locs)==expected,(prefix,expected.symmetric_difference(locs))
    visited={'/'}
    while True:
        new={u for u,v in incoming.items() if visited.intersection(v)} - visited
        if not new:
            break
        visited.update(new)
    assert all(u in visited for u in pages if u.endswith('/')),pages.keys()-visited
    for os,apps in APPS.items():
        for key,app in apps.items():
            for loc,r in app['locales'].items():
                overview=pages[path(os,loc,key)]
                assert app['name'] in overview.text_content() and len(overview.xpath('//figure//img'))==1
                assert len(r['description'].strip())>90 and r['subtitle'] and r['example'],(key,loc)
                for m in ('support','privacy'):
                    route=path(os,loc,key,m)
                    assert route in pages[path(os,loc)].xpath('//a/@href') and route in overview.xpath('//a/@href'),route
                    assert pages[route].xpath('//main//a[starts-with(@href,"mailto:")]'),route
        for slug,app in HELP_APPS[os].items():
            for lang,rec in app['locales'].items():
                for mode in ('support','privacy'):
                    route=path(os,lang,slug,mode)
                    doc=pages[route]
                    if lang in LOCALES[os]:
                        assert route in pages[path(os,lang)].xpath('//a/@href'),route
                    assert doc.get('lang')==lang and app['name'] in doc.xpath('string(//h1)'),route
                    if os=='ios':
                        assert len(doc.xpath('//main//h2'))>=3,route
                    else:
                        assert len(doc.xpath('//main//div[@class="reading"]//p'))>=3,route
                        assert len(rec[mode]['body'])>160 and rec['example'].strip(),route
                    assert len(doc.xpath('//main//a[starts-with(@href,"mailto:")]'))==1,route
                    assert len(doc.xpath('//main//nav[contains(@class,"tabs")]/a'))==2
                    assert not doc.xpath('//main//a[contains(@href,"apps.apple.com")]'),route
                    if mode=='support' and os=='ios':
                        assert len(doc.xpath('//main//ol/li'))==3
                    elif mode=='privacy':
                        assert doc.xpath('//time/@datetime'),route
    if '--lock' in sys.argv:
        lock.write_text('\n'.join(sorted(files))+'\n')
    print(len(pages),'HTML,',len(urls),'indexable,',len(files),'public files,',len(frozen),'locked URLs,',len(alternatives),'localized pages,',len(EXT),'extensions')


if __name__=='__main__':
    verify()
