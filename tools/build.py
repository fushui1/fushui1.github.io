"""Static Pages builder. Inputs contain public copy only. Run with Python 3.10+."""
from pathlib import Path
import csv
import hashlib
import json
import re
from html import escape as h
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://fushui1.github.io'
STUDIO = '/extension-studio/'
EN = 'en-US'
EMAIL = 'aiprocessingrobot@gmail.com'
WAFFO = '53b4c2ae9aa049263f44e6bffebe7075'
LOCALES = {
    'ios': dict(zip('en-US de-DE es-ES pt-BR ja fr-FR it'.split(), 'en de es pt-br ja fr it'.split())),
    'mac': {l: l for l in 'en-US de-DE ja fr-FR es-ES pt-BR zh-Hant ko'.split()}
}
LABEL = {'ios':'iPhone', 'mac':'Mac'}
INDEX = {'ios':[], 'mac':[], 'root':[]}
WRITTEN = set()


def read(file):
    return (ROOT/file).read_text(encoding='utf-8')


def asset(file):
    version = hashlib.sha256((ROOT/file).read_bytes()).hexdigest()[:10]
    return '/' + file + '?v=' + version


def write(file, text):
    if file in WRITTEN:
        raise ValueError(f'Duplicate output {file}')
    WRITTEN.add(file)
    path = ROOT/file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + '\n', encoding='utf-8')


UI = {r['id']:r for r in csv.DictReader(read('content/ui.tsv').splitlines(),delimiter='\t')}
HELP = {r['id']:r for r in csv.DictReader(read('content/mac-help.tsv').splitlines(),delimiter='\t')}
EXAMPLES = {key:details for key,*details in csv.reader(read('content/examples.tsv').splitlines(),delimiter='\t')}
EXT = json.loads(read('content/extensions.json'))
APPS = {os:{p.stem:json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT/'content'/os).glob('*.json'))} for os in LOCALES}
# Apps with support and privacy URLs can be published before a store listing.
GUIDES={p.stem:json.loads(p.read_text()) for p in sorted((ROOT/'content/ios-help').glob('*.json'))}
GUIDE_LANGS={**LOCALES['ios'],'zh-Hans':'zh-hans'}
MAC_GUIDES={p.stem:json.loads(p.read_text()) for p in sorted((ROOT/'content/mac-help').glob('*.json'))}
HELP_APPS={'ios':GUIDES,'mac':MAC_GUIDES}
HELP_LANGS={'ios':GUIDE_LANGS,'mac':{**LOCALES['mac'],'zh-Hans':'zh-Hans'}}
for platform,apps in HELP_APPS.items():
    assert not set(apps).intersection(APPS[platform])
UI['zh-Hans']=dict(language='简体中文',example='操作示例',all='全部工具',extensions='浏览器扩展',ios='iOS 应用',mac='Mac 应用',skip='跳到正文',contact='联系开发者')
def language_paths(os,slug):
    return HELP_LANGS[os] if slug in HELP_APPS[os] else LOCALES[os]

RELATIONS = [
    'hourweft meetspur', 'citesprig issuegrove', 'takethread issuegrove',
    'batchpetal hoursheaf rotanook', 'drawpivot rotanook hoursheaf', 'jambtrace snagquill printinlay',
    'odobinder refillchime hoursheaf', 'purlrelay printinlay refillchime',
    'commaloom tableskiff zipglyph', 'copytally disksprout lenstwins',
    'chapterspool tagcadence zipglyph', 'pagequota cuechalk lenstwins'
]


def path(os, lang=EN, slug='', mode=''):
    # Store support URLs use two distinct, immutable schemes.
    folder = language_paths(os,slug).get(lang, LOCALES[os][EN])
    base = '/' + os + '/' + (slug+'/' if slug else '')
    if mode and os=='ios':
        return base + folder + '/' + mode + '/'
    if mode:
        base += mode + '/'
    return base + (folder+'/' if lang in language_paths(os,slug) and lang != EN else '')


def link(route, text, cls=''):
    return f'<a href="{h(route)}" class="{cls}">{h(text)}</a>'


def icon(os, slug, size=54):
    return f'<img class="icon {os}" src="/{os}/assets/{slug}.png" width="{size}" height="{size}" alt="">'


def schema(kind, **values):
    return {'@context':'https://schema.org','@type':kind,**values}


def collection(items):
    return schema('ItemList',itemListElement=[
        {'@type':'ListItem','position':i,'name':name,'url':ORIGIN+route}
        for i,(route,name) in enumerate(items,1)])


def current_site(os, lang, slug, mode):
    labels = {
        'en-US': 'Visit the new site', 'de-DE': 'Zur neuen Website', 'es-ES': 'Ir al nuevo sitio web',
        'fr-FR': 'Visiter le nouveau site', 'it': 'Visita il nuovo sito', 'ja': '新しいサイトを見る',
        'pt-BR': 'Visitar o novo site', 'zh-Hans': '查看新版官网', 'zh-Hant': '前往新版官網', 'ko': '새 웹사이트로 이동'
    }
    language = {**GUIDE_LANGS, 'zh-Hant':'zh-hant', 'ko':'ko'}[lang]
    route = f'{os}/{slug}/' + (mode+'/' if mode else '') if slug else 'products/'
    return link(f'https://fushuilabs.com/{language}/{route}', f'Fushui Labs · {labels[lang]} →')


def render(route, title, desc, body, *, os='', lang=EN, slug='', mode='', image='/assets/mark.svg',
           structured=None, crumbs=(), search=False, index=True):
    notice = '' if route=='/' else f'<div class="wrap" style="padding-block:.75rem;font-weight:600">{current_site(os,lang,slug,mode)}</div>'
    t = UI[lang]
    url = ORIGIN+route
    if index:
        INDEX[os or 'root'].append(url)
    langs = switch = ''
    if os:
        alternatives = {l:path(os,l,slug,mode) for l in language_paths(os,slug)}
        assert route == alternatives[lang]
        options = ''.join(f'<a href="{u}" lang="{l}" hreflang="{l}"' +
                          (' aria-current="page"' if lang==l else '') + f'>{UI[l]["language"]}</a>'
                          for l,u in alternatives.items())
        switch = f'<details class="languages"><summary>{t["language"]}</summary><div>{options}</div></details>'
        alternatives['x-default'] = alternatives[EN]
        langs = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{ORIGIN}{u}">' for l,u in alternatives.items())
    data = [schema('WebPage' if slug else 'CollectionPage',url=url,name=title,description=desc,
                   inLanguage=lang,image=ORIGIN+image)]
    if route=='/':
        data.append(schema('WebSite',url=url,name='Fushui',inLanguage=lang))
    if structured:
        data.append(structured)
    if crumbs:
        data.append(schema('BreadcrumbList',itemListElement=[
            {'@type':'ListItem','position':i,'name':name,'item':ORIGIN+u}
            for i,(u,name) in enumerate([('/','Fushui'),*crumbs],1)]))
    ld = json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    primary = [(STUDIO,t['extensions']),(path('ios',lang),t['ios']),(path('mac',lang),t['mac'])]
    locale={'ko':'ko_KR','ja':'ja_JP','it':'it_IT','zh-Hant':'zh_TW','zh-Hans':'zh_CN'}.get(lang,lang.replace('-', '_'))
    nav = ''.join(link(u,n,'current' if os and u.startswith('/'+os+'/') else '') for u,n in primary)
    verification = f'<meta name="waffo-verify" content="{WAFFO}">' if route=='/' else ''
    if route=='/':
        switch = link('#help',t['contact'],'help')
    js = f'<script src="{asset("assets/search.js")}" defer></script>' if search else ''
    foot = link('/',t['all'])+nav+link('mailto:'+EMAIL,EMAIL)
    policy = ''
    if lang==EN:
        policy = '<div class="wrap policies">Browser Tools Studio '+ ' · '.join(
            link(STUDIO+u+'/',label) for u,label in [('pricing','Pricing'),('support','Support'),('terms','Terms of service'),
                                                     ('refunds','Refunds and cancellations'),('privacy','Privacy policy')])+'</div>'
    filename = route[1:] + ('' if route.endswith('.html') else 'index.html')
    write(filename,f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)}</title><meta name="description" content="{h(desc)}">
<meta name="robots" content="{'index,follow,max-image-preview:large' if index else 'noindex,follow'}">
<meta name="referrer" content="no-referrer">{verification}
<link rel="canonical" href="{url}">
{langs}
<meta property="og:type" content="website"><meta property="og:site_name" content="Fushui">
<meta property="og:url" content="{url}"><meta property="og:locale" content="{locale}">
<meta property="og:title" content="{h(title)}"><meta property="og:description" content="{h(desc)}">
<meta property="og:image" content="{ORIGIN}{image}"><meta name="twitter:card" content="{'summary_large_image' if route=='/' or (image.endswith('webp') and os=='mac') else 'summary'}">
<link rel="icon" href="{('/'+os+'/assets/'+slug+'.png') if slug else '/assets/mark.svg'}">
<link rel="stylesheet" href="{asset('assets/site.css')}">{js}
<script type="application/ld+json">{ld}</script>
</head><body>
<a class="skip" href="#main">{t['skip']}</a>
<header><div class="wrap mast">
<a class="brand" href="/"><img src="/assets/mark.svg" alt="" width="36" height="36">Fushui</a>
<nav>{nav}</nav>{switch}</div></header>
<main id="main">{notice}{body}</main>
<footer><div class="wrap bottom">{foot}</div>{policy}</footer>
</body></html>''')


def finder(t):
    return f'''<div id="search" role="search" hidden><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg>
<input type="search" aria-label="{t['search']}" placeholder="{t['search']}"><output aria-live="polite"></output></div>'''


def empty(t):
    return f'<p id="empty" class="wrap" hidden>{t["empty"]} <button id="reset">{t["reset"]}</button></p>'


def card(os,lang,key,direct=False):
    if os=='extensions':
        e = next(x for x in EXT if x['id']==key)
        name,summary,keywords=e['name'],e['title'],e['description']+' '+e['topic']+' Chrome Edge'
        img=f'<img class="icon" src="{STUDIO}assets/{key}/icon.png" width="54" height="54" alt="">'
        route=STUDIO+key+'/'
    else:
        app=APPS[os][key]
        r=app['locales'][lang]
        name=app['name']
        task=r['title'].replace(name,'').strip(' ：:–- ')
        summary=task+' · '+r['subtitle']
        keywords=r['description']+' '+LABEL[os]+' '+os
        img=icon(os,key)
        route=path(os,lang,key)
    extra=''
    if os=='extensions' and e.get('tool'):
        tool=e['tool']
        practice=tool['practice']
        keywords+=' '+' '.join(title for lang,*titles in tool['translations'] for title in titles)
        extra='<span class="shortcuts">'+''.join(link(route+item['slug']+'/',item['title']+' →') for item in (tool,practice))+'</span>'
    if direct:
        extra='<span class="shortcuts">'+''.join(link(path(os,lang,key,m),r[m]['title']) for m in ('support','privacy'))+'</span>'
    return f'''<div class="card" data-item="{h(' '.join(keywords.split()))}">{img}
<span><a href="{route}"><strong>{h(name)}</strong><span>{h(summary)}</span><i aria-hidden="true">↗</i></a>{extra}</span></div>'''


def group(os,lang=EN,home=False):
    t=UI[lang]
    keys=[e['id'] for e in EXT] if os=='extensions' else list(APPS[os])
    title='Browser extensions' if os=='extensions' else t[os]
    route=STUDIO if os=='extensions' else path(os,lang)
    go=link(route,t['open']+' →','go') if home else ''
    label='Chrome &amp; Edge' if os=='extensions' else ('iPhone' if os=='ios' else 'macOS')
    cards=''.join(card(os,lang,k,direct=not home) for k in keys)
    return f'''<section class="wrap group {os}" data-group id="{os}">
<div class="row"><h2>{title if home else label} <span class="count">{len(keys)}</span></h2>{go}</div>
<div class="grid">{cards}</div></section>'''


def home():
    entries=[(STUDIO+e['id']+'/',e['name']) for e in EXT]
    entries.extend((path(o,EN,k),app['name']) for o,apps in APPS.items() for k,app in apps.items())
    intro=f'''<section class="banner"><div class="wrap hero"><div>
<h1>Fushui Labs<br><em>has moved.</em></h1>
<p>Visit Fushui Labs for current products, guides and downloads. Earlier support pages and privacy policies remain available below.</p>
<p>{link("https://fushuilabs.com/","Go to Fushui Labs →","button")}</p>
{finder(UI[EN])}</div><img class="desk" src="/assets/desk.svg" width="540" height="380" alt=""></div></section>'''
    guides=''.join(link(STUDIO+e['id']+'/guides/'+e['guide']+'/',e['topic']) for e in EXT)
    guides+=''.join(link(path(o,EN,k)+'#example',EXAMPLES[k][0]) for o,k in [
        ('ios','batchpetal'),('ios','odobinder'),('mac','pagequota'),('mac','tableskiff')])
    body=intro+empty(UI[EN])+''.join(group(o,home=True) for o in ('extensions','ios','mac'))+f'''
<section class="wrap guides"><h2>Practical guides</h2><div>{guides}</div></section>
<section class="wrap helpbox" id="help"><div><h2>Product support</h2>
<p>Open an app above for setup steps, common questions and its privacy policy. For a browser issue, visit <a href="{STUDIO}support/">extension support</a>.</p>
<p>Include the product name, version and the step that went wrong. Leave out personal files, passwords and payment details.</p></div>
{link('mailto:'+EMAIL,EMAIL,'button')}</section>'''
    render('/', 'Fushui Labs has moved | Previous product directory',
           'Visit fushuilabs.com for our current tools. Find previous Fushui support pages, privacy policies and examples for iPhone, Mac, Chrome and Edge here.',
           body,structured=collection(entries),search=True,image='/assets/catalog.png')
    render('/404.html','Page not found | Fushui','Find product pages and support.',
           '<div class="wrap lead"><h1>Page not found</h1><p>Find your app, its support page or its privacy policy in the directory.</p>'+link('/','All tools →','button')+'</div>',index=False)


def guides(os,lang):
    cards=[]
    for slug,app in HELP_APPS[os].items():
        rec=app['locales'][lang]
        links=''.join(link(path(os,lang,slug,k),rec[k]['title']) for k in ('support','privacy'))
        cards.append(f'''<div class="card" data-item="{h(app['name']+' '+rec['subtitle'])}">{icon(os,slug)}
<span><a href="{path(os,lang,slug,'support')}"><strong>{h(app['name'])}</strong><span>{h(rec['subtitle'])}</span></a>
<span class="shortcuts">{links}</span></span></div>''')
    title=next(iter(HELP_APPS[os].values()))['locales'][lang]
    return f'''<section class="wrap group {os}" data-group id="guides"><div class="row"><h2>{h(title['support']['title'])} · {h(title['privacy']['title'])}</h2></div><div class="grid">{''.join(cards)}</div></section>'''


def directory(os,lang):
    t=UI[lang]
    title=t[os]
    desc=t[os+'Intro']
    entries=[(path(os,lang,k),app['name']) for k,app in APPS[os].items()]
    icons=''.join(icon(os,k,78) for k in list(APPS[os])[:5])
    body=f'''<section class="banner {os}"><div class="wrap hero"><div><h1>{title}</h1>
<p>{desc}</p>{finder(t)}</div><div class="swatch">{icons}</div></div></section>'''
    route=path(os,lang)
    render(route,title+' · '+t['contact']+' | Fushui',desc,
           body+empty(t)+group(os,lang)+(guides(os,lang) if HELP_APPS[os] else ''),os=os,lang=lang,search=True,structured=collection(entries),
           crumbs=[(route,title)],image='/'+os+'/assets/'+next(iter(APPS[os]))+'.png')


def product(os,lang,key,mode=''):
    t=UI[lang]
    guide=key in HELP_APPS[os]
    app=HELP_APPS[os][key] if guide else APPS[os][key]
    r=app['locales'][lang]
    name=app['name']
    root=path(os,lang,key)
    route=path(os,lang,key,mode)
    tabs=[('support',r['support']['title']),('privacy',r['privacy']['title'])]
    if guide:
        assert mode in ('support','privacy')
    else:
        tabs.insert(0,('',t['overview']))
    links=''.join(f'<a href="{path(os,lang,key,k)}"'+(' aria-current="page"' if k==mode else '')+f'>{h(label)}</a>' for k,label in tabs)
    title=r['title']+' · '+LABEL[os] if not mode else name+' · '+r[mode]['title']+' · '+LABEL[os]
    if mode=='support':
        title=r['title']+' · '+r[mode]['title']+' | '+LABEL[os]
    if not mode and lang!=EN:
        title=r['title']+' · '+t[os]
    heading=r['title'] if not mode else name+' · '+r[mode]['title']
    crumbs=[(path(os,lang),t[os]),(root,name)]
    if guide:
        crumbs=[(path(os,lang),t[os]),(route,heading)]
    elif mode:
        crumbs.append((route,r[mode]['title']))
    head=f'''<div class="wrap product {os}"><a class="back" href="{path(os,lang)}">← {t[os]}</a>
<div class="identity">{icon(os,key,84)}<div><h1>{h(heading)}</h1><p>{h(r['subtitle'])}</p></div></div>
<nav class="tabs">{links}</nav>'''
    image='/'+os+'/assets/'+key+'.png'
    structured=None
    if mode:
        info=r[mode]
        intro=r['example'] if mode=='support' and os=='mac' else ''
        prose=re.sub(r'<(?:time|h2|p class="date")[^>]*>.*?</(?:time|h2|p)>',' ',info['body'])
        prose=re.sub(r'<[^>]*>', ' ',prose)
        prose=' '.join(prose.split())
        summary=prose[:152].rsplit(' ',1)[0] if ' ' in prose[95:152] else prose[:152]
        desc=name+' · '+info['title']+' · '+summary+('…' if len(prose)>len(summary) else '')
        extra=''
        if intro:
            extra=f'<h2>{t["example"]}</h2><p>{h(intro)}</p>'
        if mode=='support' and key in HELP:
            question,answer=HELP[key][lang].split('|')
            extra+=f'<h2>{h(question)}</h2><p>{h(answer)}</p>'
        if info.get('intro'):
            desc=info['intro']
            info=dict(info,body='<p class="leadcopy">'+h(desc)+'</p>'+info['body'])
        topic=quote(name+' '+info['title'])
        mail=link('mailto:'+EMAIL+'?subject='+topic,EMAIL,'email')
        contact=info['contact']
        if guide and '<h2>' not in contact:
            contact=re.sub(r'(<aside[^>]*>)',lambda m:m[1]+'<h2>'+h(t['contact'])+'</h2>',contact,count=1)
        if EMAIL not in re.sub(r'<[^>]*>','',contact):
            contact=contact.replace('</aside>',mail+'</aside>')
        body=f'''<div class="reading"><div>{info['body']}{extra}</div>{contact}</div>'''
    else:
        paras=[v.strip() for v in r['description'].splitlines() if v.strip()]
        desc=paras[0]
        image=f'/{os}/assets/{key}-{lang}.webp'
        shotlang=lang
        if not (ROOT/image[1:]).is_file():
            image=f'/{os}/assets/{key}-{EN}.webp'
            shotlang=EN
        question,story,check,alt=EXAMPLES[key]
        if lang!=EN:
            alt=name+' · '+r['subtitle']
        caption=LABEL[os]+' · '+UI[shotlang]['language']+' ↗'
        shot=f'''<figure><a href="{image}"><img class="screen" src="{image}" alt="{h(alt)}"><span>{caption}</span></a></figure>'''
        sections=''.join(f'<p>{h(p)}</p>' for p in paras[1:])
        tasks='<ul>'+''.join(f'<li>{h(v)}</li>' for v in r['tasks'])+'</ul>' if 'tasks' in r else ''
        if lang!=EN:
            question,story,check=t['example'],r['example'],''
        store=link(app['store'],'App Store ↗','button') if app.get('store') else ''
        if store and not re.fullmatch(r'https://apps.apple.com/(?:[a-z]{2}/)?app/(?:[a-z0-9-]+/)?id[0-9]+',app['store']):
            raise ValueError('Invalid listing for '+key)
        body=f'''<div class="feature"><div><p class="leadcopy">{h(paras[0])}</p>
<div class="actions">{store}{link(path(os,lang,key,'support'),r['support']['title']+' →','button')}{link(path(os,lang,key,'privacy'),r['privacy']['title'])}</div>
<h2>{t['features']}</h2>{sections}{tasks}</div>{shot}</div>
<section class="example" id="example"><h2>{h(question)}</h2><p>{h(story)}</p>{('<p>'+h(check)+'</p>') if check else ''}</section>'''
        structured=schema('MobileApplication' if os=='ios' else 'SoftwareApplication', name=name, url=ORIGIN+route,
                          description=desc,inLanguage=lang,operatingSystem='iOS' if os=='ios' else 'macOS',
                          screenshot=ORIGIN+image,image=ORIGIN+'/'+os+'/assets/'+key+'.png',
                          featureList=r.get('tasks',[r['subtitle']]))
        if store:
            structured['installUrl']=app['store']
    related=list(dict.fromkeys(w for row in RELATIONS if key in row.split() for w in row.split() if w!=key and w in APPS[os]))[:3]
    if not guide and not related:
        raise ValueError('Add a related group for '+key)
    if lang==EN and key in ('commaloom','tableskiff') and mode!='privacy':
        body+='<p class="bridge">'+link(STUDIO+'tablattice/guides/csv-leading-zeros/','Spreadsheet guide · Keep leading zeros and long IDs when opening a CSV →')+'</p>'
    if not guide and mode!='privacy':
        body+=f'<section class="related"><h2>{t["related"]}</h2><div class="grid">'+''.join(card(os,lang,s) for s in related)+'</div></section>'
    render(route,title,desc,head+body+'</div>',os=os,lang=lang,slug=key,mode=mode,image=image,
           structured=structured,crumbs=crumbs,index=not (os=='mac' and mode=='privacy'))


def build():
    home()
    for os,langs in LOCALES.items():
        for lang in langs:
            directory(os,lang)
            for key,app in APPS[os].items():
                assert re.fullmatch('[a-z0-9-]+',key) and set(app['locales'])==set(langs)
                for mode in ('','support','privacy'):
                    product(os,lang,key,mode)
        for key,app in HELP_APPS[os].items():
            assert re.fullmatch('[a-z0-9-]+',key) and set(app['locales'])==set(HELP_LANGS[os])
            for lang in HELP_LANGS[os]:
                for mode in ('support','privacy'):
                    product(os,lang,key,mode)
    for section,urls in INDEX.items():
        prefix='' if section=='root' else section+'/'
        if not prefix:
            urls=urls+INDEX['ios']+INDEX['mac']+re.findall('<loc>(.*?)</loc>',read('../extension-studio/docs/sitemap.xml'))
        xml='\n'.join('  <url><loc>'+h(u)+'</loc></url>' for u in sorted(urls))
        write(prefix+'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+xml+'\n</urlset>')
    write('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\nSitemap: {ORIGIN}{STUDIO}sitemap.xml')
    print(len(WRITTEN),'files generated')


if __name__=='__main__':
    build()
