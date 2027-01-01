"""Startseite, gemeinsame Navigation und lokale Suche. Funktioniert ohne externe Bibliotheken."""
from html import escape as q, unescape
from pathlib import Path
from string import Template
from urllib.parse import urlsplit
import json
import re
from angebote import REIHE, BUDGETS, wochenliste, geld, kartenhinweis
from mausgroesse import groessenvergleich

TPL = Path(__file__).parent / 'vorlagen'
NAV = [('/', 'Übersicht'), ('/gaming-pcs/', 'Fertig-PCs'), ('/pc-teile/', 'PC-Teile'),
       ('/ratgeber/', 'Ratgeber'), ('/vergleiche/', 'Vergleiche')]
MAUS = '/vergleiche/gaming-maeuse/kabellose-gaming-maeuse-bis-50-euro/'
MONITOR = '/vergleiche/monitore/fortnite/'


def tpl(name):
    return (TPL / ('studio-'+name+'.tpl')).read_text(encoding='utf-8').strip()


def icon(key, css='ic'):
    return f'<svg class="{css}" aria-hidden="true"><use href="#i-{key}"/></svg>'


def pfeil():
    return '<span class="arr">'+icon('arrow')+'</span>'


def wochenkarten(daten, woche):
    bereiche = {slug:i for i,(slug,_,_) in enumerate(BUDGETS,1)}
    tags = []
    rows = []
    for i, key in enumerate(dict.fromkeys([*woche,*daten])):
        p = daten[key]
        name = q(p['kurz'])
        url = f'/gaming-pcs/angebote/{key}/'
        gpu, cpu = p['karte']['GPU'],p['karte']['CPU']
        ram, ssd = p['stichworte'][:2]
        preis = geld(p).removeprefix('ab ca. ')
        rows.append(dict(name=p['kurz'],price=preis,euro=p['budget_ab_euro'],
                     specs=[gpu,cpu,ram,ssd.removesuffix(' SSD'),p['merkmale'].get('Betriebssystem','Keine Angabe')]))
        role = q(p.get('auswahlgrund') or p.get('einsatz') or 'Fertig-PC')
        text = q(kartenhinweis(p,{}))
        if key in REIHE:
            photo = f'<span class="shot" style="--at:{REIHE[key]}%"></span>'
        else:
            css = 'pack white' if p['kartenbild'].endswith('.jpg') else 'pack'
            photo = f'<img src="{q(p["kartenbild"])}" class="{css}" alt="" loading="lazy" decoding="async">'
        hidden = '' if key in woche else ' hidden'
        tags.append(f'''<article class="card" data-id="{i}" data-range="{bereiche[p['kategorie']]}" data-week="{int(key in woche)}"{hidden}>
<a class="still" href="{url}" aria-label="{name} ansehen" tabindex="-1">{photo}<small>Symbolbild</small></a>
<div class="inside"><div class="hint">{role}</div><h3><a href="{url}">{name}</a></h3>
<p class="why">{text}</p>
<ul class="facts"><li>{icon('gpu')}{q(gpu)}</li><li>{icon('cpu')}{q(cpu)}</li>
<li>{icon('ram')}{q(ram.split(' DDR')[0])} RAM · {q(ssd)}</li></ul>
<div class="base"><strong><span>ab ca.</span> {preis}</strong><a href="{url}" class="more" aria-label="Details zu {name}">Details {icon('arrow')}</a></div>
</div></article>''')
    return '\n'.join(tags),json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')


def mausformen(models):
    # Dieselben Fotos, Konturen und Längen wie im vollständigen Vergleich.
    html = groessenvergleich(models)
    layers = re.findall(r'<button [^>]+class="ms-layer"[^>]*>(.*?)</button>',html,re.S)
    groesste = max(p['masse_mm']['laenge'] for p in models)
    out = []
    for i,(p,layer) in enumerate(zip(models,layers)):
        l, b = p['masse_mm']['laenge'], p['masse_mm']['breite']
        layer = layer.replace('alt=""', f'alt="{q(p["kurz"])}"')
        out.append(f'<div class="mouse m{i}" style="--length:{l/groesste:.6f};--aspect:{b/l:.6f}">{layer}</div>')
    return ''.join(out)


def artikelkarten(start, ratgeber):
    items = {a['route'].strip('/').split('/')[-1]:a for a in ratgeber}
    order = list(start['ratgeber'])
    lead = start.get('aufmacher')
    if lead in order:
        order.insert(0,order.pop(order.index(lead)))
    cards = []
    for n,key in enumerate(order):
        a = items[key]
        b = a['bild']
        info = start.get('kurztexte',{}).get(key,{})
        url = q(a['route'])
        title = q(info.get('titel',a.get('kartentitel',a['kurztitel'])))
        text = q(info.get('text',a['teaser']))
        src = q(b['src'] if n==0 else b.get('klein',b['src']))
        photo = f'<img src="{src}" alt="" loading="lazy" decoding="async">'
        if not n:
            more = q(info.get('link','Zum Ratgeber'))
            cards.append(f'<a href="{url}" class="lead">{photo}<div class="leadcopy"><h3>{title}</h3><p>{text}</p>'
                         f'<div class="cap">{pfeil()}{more}</div></div></a><div class="other">')
        else:
            tag = q(info.get('rubrik',a['redaktion'].get('kategorie','Ratgeber')))
            cards.append(f'<a href="{url}" class="article"><span class="art">{photo}</span><div>'
                         f'<span class="hint">{tag}</span><h3>{title}</h3><p>{text}</p></div>{icon("rightup")}</a>')
    return ''.join(cards)+'</div>' if cards else ''


def startseite(lesen, lokal, origin, start, ratgeber, highlights, produkte, foto):
    alle = lesen('angebote/gaming-pcs.json')
    aktiv = {k:p for k,p in sorted(alle.items(),key=lambda kv:kv[1]['budget_ab_euro']) if p['aktiv']}
    cfg = lesen('angebote/wochenansicht.json')
    keys = list(dict.fromkeys([k for k in cfg['woche'] if k in aktiv]+list(aktiv)))[:3]
    primary = cfg['fokus'] if cfg['fokus'] in aktiv else next(iter(keys),None)
    fokus = f'/gaming-pcs/angebote/{primary}/' if primary else '/gaming-pcs/'
    label = 'Zum Wochenmodell '+aktiv[primary]['kurz']+' (Symbolbild)' if primary else 'Zur PC-Übersicht'
    cards, rows = wochenkarten(aktiv,keys)
    tiers = ['<a class="tier" href="/gaming-pcs/" aria-current="true">Alle Budgets</a>']
    for tier,(slug,name,_) in enumerate(BUDGETS,1):
        if any(p['kategorie']==slug for p in aktiv.values()):
            tiers.append(f'<a class="tier" data-range="{tier}" href="/gaming-pcs/{slug}/">{q(name)}</a>')
    if [a['route'] for a in highlights] == [MAUS, MONITOR]:
        vergleich = Template(tpl('vergleiche')).substitute(
            maeuse=mausformen([produkte['gaming-maeuse'][m['produkt']] for m in highlights[0]['auswahl']]))
    else:
        vergleich = ''
        for a in highlights:
            img = foto(a,produkte[a['kategorie']],'/',card=True)
            vergleich += (f'<a href="{q(a["route"])}" class="feature other-feature">'
                          f'<div class="ft"><h3>{q(a["kurztitel"])}</h3><p>{q(a.get("teaser",""))}</p></div>'
                          f'<div class="product-zone">{img}</div><span class="cap">{pfeil()}Zum Vergleich</span></a>')
    home = Template(tpl('start')).substitute(fokus=fokus,fokus_label=q(label),karten=cards,daten=rows,
            filter=''.join(tiers),vergleiche=vergleich,ratgeber=artikelkarten(start,ratgeber))
    return lokal(wochenliste(home,[(k,aktiv[k]) for k in keys],origin),'/')


def suche(xml, dateien, pfad, origin):
    index = []
    for link in re.findall(r'<loc>([^<]+)</loc>',xml):
        route = urlsplit(link).path
        path = pfad(route)
        source = dateien[path] if path in dateien else path.read_text(encoding='utf-8')
        h1 = re.search(r'<h1\b[^>]*>(.*?)</h1>', source,re.S)
        title = unescape(re.sub(r'<[^>]+>', ' ', h1[1])).replace('\xad','')
        title = ' '.join(title.split())
        category = next((name for base,name in NAV[1:] if route.startswith(base)),'PCScout')
        index.append([route,title,category])
    return tpl('suche').replace('/*PCSCOUT_INDEX*/',json.dumps(index,ensure_ascii=False,separators=(',',':'))) + '\n'


def rahmen(source, route, lokal):
    # Überschreibbare Bereiche für die manuell und die automatisch gepflegten Seiten.
    if 'data-route=' not in source or '<header class="mast' not in source:
        return source
    def links(s):
        return s if route=='/404.html' else lokal(s,route)
    source = re.sub(r'<!--studio-->(.*?)<!--/studio-->','',source,flags=re.S)
    source = source.replace('<meta name="theme-color" content="#101414">','<meta name="theme-color" content="#ffffff">')
    styles = ['studio']
    if 'class="wrap mouse-page' in source or 'class="pc-reading"' in source or 'class="wrap basic pc-reading"' in source:
        styles.append('studio-leser')
    if 'guides-page' in source or 'class="wrap cmp-journal"' in source:
        styles.append('studio-index')
    if route.startswith(('/gaming-pcs/','/pc-teile/')):
        styles.append('studio-produkte')
    css = ''.join(f'<link rel="stylesheet" href="/assets/{k}.css">' for k in styles)
    source = source.replace('</head>','<!--studio-->'+links(css)+'<!--/studio--></head>')
    nav = []
    for base,name in NAV:
        where = '/gaming-pcs/' if route.startswith('/vergleiche/gaming-pcs/') else route
        current = ' aria-current="page"' if base==route else (' aria-current="location"' if base!='/' and where.startswith(base) else '')
        nav.append(f'<a href="{base}" data-route="{base}"{current}>{name}</a>')
    icons = dict(suche=icon('search','st-ic'),ende=icon('x','st-ic'))
    header = Template(tpl('kopf')).substitute(navigation=''.join(nav),menue=icon('bars','st-ic'),**icons)
    footer = Template(tpl('fuss')).substitute(**icons)
    source = re.sub(r'<header class="mast[^"]*">.*?</header>',lambda _:links(header),source,count=1,flags=re.S)
    source = re.sub(r'<footer(?: class="studio-footer")?>.*?</footer>',lambda _:links(footer.split('</footer>')[0]+'</footer>'),source,count=1,flags=re.S)
    source = source.replace('<header class="mast studio-top">','<!--studio-->'+tpl('symbole')+'<!--/studio--><header class="mast studio-top">',1)
    extra = footer.split('</footer>')[1]+links('<script defer src="/assets/studio-suche.js"></script>')
    source = source.replace('</body>', '<!--studio-->'+extra+'<!--/studio--></body>')
    return source
