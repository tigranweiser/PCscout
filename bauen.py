"""PCScout-Redaktion: lokale Daten in fertige statische Vergleichsseiten übersetzen."""
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import json
import os
import posixpath
import re
import tempfile
import sys

sys.dont_write_bytecode = True
from angebote import BUDGETS, produktseiten
from mausgroesse import groessenvergleich, masswert
import esport
import redaktion

PFLEGE = Path(__file__).resolve().parent
SITE = PFLEGE.parent
ORIGIN = 'https://pcscout.com'
HUB = '/vergleiche/'
PRO_SEITE = 16
TYPEN = {'budget': 'Budgetvergleich', 'direkt': 'Direktvergleich', 'top5': 'Top 5', 'redaktion': 'Vergleich', 'vergleich': ''}
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
XML_NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'
Q = escape


def lesen(p):
    return json.loads((PFLEGE / p).read_text(encoding='utf-8'))


def vorlage(name):
    return (PFLEGE / 'vorlagen' / (name + '.tpl')).read_text(encoding='utf-8')


def check_slug(value):
    if not SLUG.fullmatch(value):
        raise ValueError('Ungültiger URL-Teil: ' + value)


def pfad(route):
    return SITE / route.strip('/') / 'index.html'


def relativ(route, target):
    if not target.startswith('/') or target.startswith('//'):
        return target
    path, marker, fragment = target.partition('#')
    value = posixpath.relpath(path, route)
    if path.endswith('/'):
        value = './' if value == '.' else value + '/'
    return value + marker + fragment


def lokal(html, route):
    # href und src bleiben sowohl auf der Domain als auch unter einem Projektpfad gültig.
    return re.sub(r'\b(href|src)="(/[^"]*)"', lambda m: f'{m[1]}="{relativ(route, m[2])}"', html)


def atomic_write(path, value):
    data = value.encode('utf-8')
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
        os.chmod(temp, 0o644)
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def daten():
    kategorien = lesen('kategorien.json')
    produkte = {}
    artikel = {}
    for name in kategorien:
        check_slug(name)
    for f in sorted((PFLEGE / 'vergleiche').glob('*/*.json')):
        cat = f.parent.name
        check_slug(f.stem)
        if cat not in produkte:
            produkte[cat] = lesen(kategorien[cat].get('katalog', 'produkte/' + cat + '.json'))
        cfg = lesen(f)
        typ = cfg['typ']
        ids = [x['produkt'] for x in cfg['auswahl']]
        if typ not in TYPEN or len(set(ids)) != len(ids) or len(ids) < 2:
            raise ValueError(f'Ungültige Auswahl oder Vergleichsart in {f.name}')
        if typ in ('top5', 'direkt') and len(ids) != {'top5': 5, 'direkt': 2}[typ]:
            raise ValueError(f'Falsche Anzahl Produkte in {f.name}')
        for key in ids:
            product = produkte[cat][key]
            if not (SITE / product['bild'].lstrip('/')).is_file():
                raise ValueError('Produktbild fehlt: ' + product['bild'])
            if urlsplit(product['angebot']['url']).scheme != 'https':
                raise ValueError('Händlerlink benötigt https: ' + key)
        route = HUB + cat + '/' + f.stem + '/'
        artikel[route] = dict(cfg, kategorie=cat, route=route)
    for field in ['titel','h1']:
        values = [item[field].casefold() for item in artikel.values()]
        if len(values) != len(set(values)):
            raise ValueError('Doppelte Seitenüberschrift: ' + field)
    pairs = []
    for item in artikel.values():
        if item['typ'] == 'direkt':
            pairs.append((item['kategorie'], frozenset(x['produkt'] for x in item['auswahl'])))
    if len(pairs) != len(set(pairs)):
        raise ValueError('Dasselbe Produktpaar hat bereits einen Direktvergleich.')
    return kategorien, produkte, artikel


def bild(p, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{Q(p["bild"])}" alt="{Q(p["alt"])}" width="{p["breite"]}" '
            f'height="{p["hoehe"]}" {load} decoding="async">')


def hero_bild(item, katalog, route, eager=False, card=False):
    h = item.get('bild')
    if not h:
        chosen = [katalog[x['produkt']] for x in item['auswahl']]
        variant = 'cmp-pair' if len(chosen) == 2 else 'cmp-model-group'
        return f'<div class="{variant}">' + ''.join(bild(x, eager) for x in chosen) + '</div>'
    if card and 'karte' in h:
        h = h['karte']
    elif not card and 'artikel' in h:
        h = dict(h['artikel'], alt=h['alt'])
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    small = ''
    if h.get('klein'):
        sizes = '(max-width:730px) 95vw, 50vw'
        small = f' srcset="{Q(relativ(route,h["klein"]))} 768w, {Q(relativ(route,h["src"]))} {h["breite"]}w" sizes="{sizes}"'
    return (f'<img src="{Q(h["src"])}"{small} width="{h["breite"]}" height="{h["hoehe"]}" '
            f'alt="{Q("" if card else h["alt"])}" {load} decoding="async">')


def karte(item, katalog, route):
    extra = ' gear-feature' if item.get('redaktion') else ''
    label = item.get('redaktion', {}).get('spiel') or TYPEN[item["typ"]]
    formatzeile = f'<span class="cmp-label">{Q(label)}</span>' if label else ''
    return (f'<a class="cmp-feature{extra}" href="{item["route"]}"><div class="cmp-feature-art">'
            + hero_bild(item,katalog,route,card=True) + '</div><div class="cmp-feature-copy">'
            + f'{formatzeile}<h3>{Q(item["kurztitel"])}</h3>'
            + f'<p>{Q(item["teaser"])}</p><span class="cmp-action">Zum Vergleich</span></div></a>')


def auswahlgruppen(cat, cfg, items):
    routen = {item['route'] for item in items}
    if cat == 'gaming-pcs':
        bereiche = [(f'/gaming-pcs/{slug}/', label) for slug, label, _ in BUDGETS]
    else:
        bereiche = []
        for slug, label in cfg.get('budgetlinks', {}).items():
            ziel = f'{HUB}{cat}/{slug}/'
            if ziel in routen:
                bereiche.append((ziel, label))
    spiele = []
    for item in items:
        spiel = item.get('esport', {}).get('spiel') or item.get('redaktion', {}).get('spiel')
        if spiel:
            spiele.append((item['route'], spiel))
    return [(name, links) for name, links in [('Nach Budget', bereiche), ('Nach Spiel', spiele)] if links]


def auswahlnavigation(gruppen, name):
    ausgabe = []
    for titel, auswahl in gruppen:
        links = ''.join(f'<li><a href="{Q(ziel)}">{Q(label)}</a></li>' for ziel, label in auswahl)
        beschriftung = titel.replace('Nach ', 'nach ', 1)
        ausgabe.append(f'<nav class="cmp-price-ranges" aria-label="{Q(name)} {Q(beschriftung)}">'
                       f'<span>{Q(titel)}</span><ul>{links}</ul></nav>')
    return ''.join(ausgabe)


def kategoriefilter(kategorien):
    auswahl = []
    for slug, cfg in [('alle', {'name': 'Alle'}), *kategorien.items()]:
        name = cfg.get('filtername', cfg['name'])
        checked = ' checked' if slug == 'alle' else ''
        foto = cfg.get('filterbild')
        motiv = (f'<img src="{Q(foto)}" alt="" width="144" height="74" decoding="async">'
                 if foto else '<i class="cmp-all-mark" aria-hidden="true"></i>')
        auswahl.append(f'<label class="cmp-category-choice"><input type="radio" name="vergleichskategorie" '
                       f'value="{slug}"{checked}><span class="cmp-cat-face">{motiv}<b>{Q(name)}</b></span></label>')
    return ('<fieldset class="cmp-category-filter"><legend>Produktkategorie</legend>'
            '<div class="cmp-category-options">' + ''.join(auswahl) + '</div></fieldset>')


def filterstil(kategorien):
    # Native Optionen funktionieren auch in der eigenständigen Vorschau ohne JavaScript.
    rules = [f'.cmp-directory:has(input[value="{slug}"]:checked) > [data-kategorie="{slug}"] '
             '{ display: block; }' for slug in kategorien]
    return '<style data-kategoriefilter>\n' + '\n'.join(rules) + '\n</style>\n'


def vergleichsgruppe(slug, cfg, items, katalog, gruppen):
    name = Q(cfg.get('filtername', cfg['name']))
    title = f'<h2 id="gruppe-{slug}">{name}</h2>'
    section = f'<section class="cmp-hub-group" data-kategorie="{slug}" aria-labelledby="gruppe-{slug}"'
    ziel = kategorie_pfad(slug, bestand=cfg.get('bestandsseite'))
    if items and cfg.get('bestandsseite'):
        ziel += '#produktvergleiche'
    group_link = f'<a href="{Q(ziel)}">{Q(cfg.get("linktext", "Zur Kategorie"))}</a>'
    head = f'<div class="cmp-section-head">{title}{group_link}</div>'
    vorschlaege = ''.join(karte(item, katalog, HUB) for item in items[:2])
    filterziele = {ziel for _, links in gruppen for ziel, _ in links}
    weitere = ''.join(karte(item, katalog, HUB) for item in items[2:] if item['route'] in filterziele)
    return (section + ' data-vergleichsvorschau>' + head + auswahlnavigation(gruppen, cfg['name'])
            + '<button type="button" class="cmp-preview-reset" hidden>Auswahl zurücksetzen</button>'
            + '<span class="sr-only" role="status"></span>'
            + f'<div class="cmp-collection cmp-hub-cards" id="karten-{slug}">{vorschlaege}</div>'
            + f'<template>{weitere}</template></section>')


def button(product, linktext=None):
    if product.get('aktiv') is False:
        return '<p>Dieses Modell gehört zur früheren Auswahl. Die verfügbaren Alternativen findest du in der Angebotsübersicht.</p>'
    a = product['angebot']
    sponsored = a.get('affiliate', False)
    rel = ' rel="sponsored nofollow noopener"' if sponsored else ''
    marker = '<small>Werbelink</small>' if sponsored else ''
    if a.get('suche'):
        return (f'<div class="mouse-buy"><a class="btn btn-lime" href="{Q(a["url"])}"{rel} '
                f'aria-label="{Q(product["name"])} bei Amazon suchen">Modell bei Amazon suchen</a>{marker}</div>')
    aria = f'Aktuellen Preis für {product["kurz"]} bei {a["shop"]} prüfen'
    text = linktext or f'Aktuellen Preis bei {a["shop"]} prüfen'
    return (f'<div class="mouse-buy"><a class="btn btn-lime" href="{Q(a["url"])}"{rel} aria-label="{Q(aria)}">'
            f'{Q(text)}</a>{marker}</div>')


def modellkarte(pick, p, ausstattung, detail=None):
    paras = ''.join(f'<p>{s}</p>' for s in pick['absaetze'])
    more = f'<a class="cmp-detail-link" href="{Q(detail)}">Ausstattung und Angebotsdetails ansehen</a>' if detail else ''
    return (f'<section class="mouse-model" id="{Q(p["anker"])}" data-mouse-model="{Q(pick["produkt"])}">'
            f'<div class="mouse-model-art">{bild(p)}</div><div class="mouse-model-copy">'
            f'<span class="cmp-label">{Q(pick["urteil"])}</span><h3>{Q(p["name"])}</h3>'
            + paras + ausstattung + button(p) + more + '</div></section>')


def ausstattungsdaten(cat, item, produkt):
    facts = []
    kurzwerte = cat.get('kurzwerte', {})
    for key in item.get('merkmale', cat['merkmale']):
        if key in kurzwerte:
            field, subkey = kurzwerte[key]
            value = produkt[field][subkey]
        else:
            value = masswert(produkt, key)
        facts.append(f'<div><dt>{Q(key)}</dt><dd>{Q(value)}</dd></div>')
    return ('<details class="mouse-expand cmp-specs"><summary>Technische Daten</summary>'
            '<dl class="fact-list">' + ''.join(facts) + '</dl></details>')


def artikel_inhalt(item, cat, katalog):
    route = item['route']
    modelle = [katalog[p['produkt']] for p in item['auswahl']]
    photo = hero_bild(item, katalog, route, eager=True)
    if item.get("redaktion"):
        return redaktion.artikel(item, katalog, photo, bild, button)
    if item.get("esport"):
        return esport.inhalt(item, katalog, photo, bild, button)
    caption = item.get('bild', {}).get('legende', '' if item.get('bild') else 'Illustrationen der verglichenen Modelle.')
    legende = f'<figcaption>{Q(caption)}</figcaption>' if caption else ''
    rubrik = ' · '.join(filter(None, (cat['name'], TYPEN[item['typ']])))
    out = [f'<article class="wrap mouse-page"><header class="mouse-hero"><div class="mouse-heading">'
           f'<span class="cmp-label">{Q(rubrik)}</span><h1>{Q(item["h1"])}</h1>'
           f'<p>{Q(item["einleitung"])}</p><span class="mouse-reading">{int(item["lesezeit"])} Minuten Lesezeit</span>'
           f'</div><figure>{photo}{legende}</figure></header>']
    jumps = [('empfehlungen','Empfehlungen')]
    if item.get('finder') == 'mauswahl':
        jumps.insert(0, ('mauswahl','Maus auswählen'))
    if item.get('groessenvergleich'):
        jumps.insert(0, ('groessenvergleich','Größenvergleich'))
    if item['abschnitte']:
        first = item['abschnitte'][0]
        jumps.append((first['id'], first.get('kurz', first['titel'])))
    if item['fragen']:
        jumps.append(('fragen','Häufige Fragen'))
    out.append('<nav class="mouse-jumps" aria-label="In diesem Vergleich">'+''.join(
        f'<a href="#{Q(i)}">{Q(t)}</a>' for i,t in jumps)+'</nav>')
    if item.get('groessenvergleich'):
        out.append(groessenvergleich(modelle))
    if item.get('finder') == 'mauswahl':
        out.append(vorlage('mauswahl'))
    out += [f'<section class="mouse-section" id="empfehlungen"><h2>{Q(item["auswahl_titel"])}</h2>']
    if item.get('preishinweis'):
        out.append(f'<p>{Q(item["preishinweis"])}</p>')
    if any(p['angebot'].get('affiliate') for p in modelle):
        note = 'Für qualifizierte Käufe über die als Werbelink gekennzeichneten Angebote können wir eine Provision erhalten.'
        if any(p['angebot']['shop']=='Amazon' and p['angebot'].get('affiliate') for p in modelle):
            note = 'Als Amazon-Partner verdiene ich an qualifizierten Verkäufen. Die entsprechenden Buttons sind als Werbelink gekennzeichnet.'
        out.append(f'<p class="mouse-disclosure">{note}</p>')
    out.append('<div class="mouse-models" id="ausstattung">')
    for pick, produkt in zip(item['auswahl'], modelle):
        detail = cat['detailbasis'] + pick['produkt'] + '/' if cat.get('detailbasis') else None
        out.append(modellkarte(pick, produkt, ausstattungsdaten(cat, item, produkt), detail))
    out.append('</div>')
    if item.get('tabellenhinweis'):
        out.append(f'<p class="mouse-disclosure">{Q(item["tabellenhinweis"])}</p>')
    out.append('</section>')
    for section in item['abschnitte']:
        out.append(f'<section class="mouse-section mouse-content" id="{Q(section["id"])}"><h2>{Q(section["titel"])}</h2>')
        for block in section['inhalt']:
            tag = block['typ']
            if tag not in ('p','h3'):
                raise ValueError('Unbekannter Inhaltsblock: ' + tag)
            out.append(f'<{tag}>{block["text"]}</{tag}>')
        out.append('</section>')
    if item['fragen']:
        out += ['<section class="mouse-section" id="fragen"><h2>Fragen vor dem Kauf</h2>']
        for faq in item['fragen']:
            out.append(f'<details class="mouse-expand"><summary>{Q(faq["frage"])}</summary><p>{faq["antwort"]}</p></details>')
        out.append('</section>')
    sources = []
    for p in modelle:
        source = dict(p['quelle'], url=p['quelle'].get('url', p['angebot']['url']))
        if cat.get('detailbasis'):
            source['titel'] = p['kurz'] + ' bei ' + p['angebot']['shop']
        sources.append(source)
    links = ''.join(f'<li><a href="{Q(s["url"])}">{Q(s["titel"])}</a></li>' for s in sources)
    out.append(f'<section class="mouse-sources"><h2>So vergleichen wir</h2><p>{Q(item["methode"])}</p><ul>{links}</ul></section>')
    if item.get('weiter'):
        suggestions = ''.join(f'<li><a href="{Q(s["pfad"])}">{Q(s["titel"])}</a></li>' for s in item['weiter'])
        out.append(f'<nav class="mouse-sources" aria-label="Weitere Vergleiche"><h2>Weiter vergleichen</h2><ul>{suggestions}</ul></nav>')
    return ''.join(out) + '</article>'


def layout(route, titel, beschreibung, crumbs, inhalt, ogbild, item=None, liste=None, seitenstil=''):
    absolute = ORIGIN+route
    bread = ''.join(f'<li><a href="{Q(u)}">{Q(t)}</a></li>' for t,u in crumbs[:-1])
    bread += f'<li aria-current="page">{Q(crumbs[-1][0])}</li>'
    schema_b = [{'@type':'ListItem','position':i,'name':t,'item':ORIGIN+u} for i,(t,u) in enumerate(crumbs,1)]
    page = {'@type':'WebPage' if item else 'CollectionPage','@id':absolute+'#seite','url':absolute,
            'name':titel,'description':beschreibung,'inLanguage':'de-DE','isPartOf':{'@id':ORIGIN+'/#website'},
            'breadcrumb':{'@id':absolute+'#brotkrumen'}}
    graph = [page,{'@type':'BreadcrumbList','@id':absolute+'#brotkrumen','itemListElement':schema_b}]
    if liste:
        graph.append({'@type':'ItemList','@id':absolute+'#auswahl','itemListElement':[
            {'@type':'ListItem','position':i,'name':t,'url':u} for i,(t,u) in enumerate(liste,1)]})
        page['mainEntity'] = {'@id':absolute+'#auswahl'}
    if item and item.get('esport'):
        graph.append({'@type':'Article','@id':absolute+'#artikel','headline':item['h1'],
            'description':beschreibung,'image':ORIGIN+ogbild,'inLanguage':'de-DE','articleSection':'Gaming-Mäuse',
            'author':{'@type':'Organization','name':'PCScout','url':ORIGIN+'/'},'mainEntityOfPage':{'@id':page['@id']},
            'mainEntity':{'@id':absolute+'#auswahl'},'citation':item['esport']['quelle']})
        page['mainEntity'] = {'@id':absolute+'#artikel'}
        seitenstil += '<link rel="stylesheet" href="/assets/esport.css">'
    if item and item.get('redaktion'):
        info = item['redaktion']
        story = {
            '@type':'Article', '@id':absolute+'#artikel', 'headline':item['h1'],
            'description':beschreibung, 'image':ORIGIN+ogbild, 'inLanguage':'de-DE',
            'articleSection':info['rubrik'],
            'author':{'@type':'Organization','name':'PCScout','url':ORIGIN+'/'},
            'mainEntityOfPage':{'@id':page['@id']},
            'citation':info['quellen'],
        }
        if liste:
            story['mainEntity'] = {'@id':absolute+'#auswahl'}
        graph.append(story)
        page['mainEntity'] = {'@id':absolute+'#artikel'}
        seitenstil += '<link rel="stylesheet" href="/assets/redaktion.css">'
    schema = json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    script = '<script src="/assets/mauswahl.js" defer></script>' if item and item.get('finder')=='mauswahl' else ''
    if item and item.get('groessenvergleich'):
        script += '<script src="/assets/mausgroesse.js" defer></script>'
        seitenstil += '<link rel="stylesheet" href="/assets/mausgroesse.css">'
    if item and item.get('redaktion', {}).get('werkzeug'):
        script += '<script src="/assets/vergleichswerkzeuge.js" defer></script>'
        seitenstil += '<link rel="stylesheet" href="/assets/vergleichswerkzeuge.css">'
    text = Template(vorlage('seite')).substitute(titel=Q(titel+' | PCScout'),beschreibung=Q(beschreibung),canonical=absolute,
        ogtyp='article' if item else 'website',ogbild=ORIGIN+ogbild,schema=schema,route=route,
        navstate='page' if route==HUB else 'location',brot='<div class="wrap"><nav class="bread" aria-label="Brotkrumennavigation"><ol class="cmp-crumbs">'+bread+'</ol></nav></div>',
        inhalt=inhalt,skript=script,seitenstil=seitenstil)
    if route.startswith('/vergleiche/gaming-pcs/'):
        text = text.replace('data-route="/vergleiche/" aria-current="location"', 'data-route="/vergleiche/"')
        text = text.replace('data-route="/gaming-pcs/">Fertig-PCs', 'data-route="/gaming-pcs/" aria-current="location">Fertig-PCs')
    elif route.startswith(redaktion.RATGEBER):
        text = text.replace('data-route="/vergleiche/" aria-current="location"', 'data-route="/vergleiche/"')
        text = text.replace('data-route="/ratgeber/">Ratgeber', 'data-route="/ratgeber/" aria-current="location">Ratgeber')
    return lokal(text,route)


def index_kopf(h1, lead=''):
    intro = f'<p>{Q(lead)}</p>' if lead else ''
    return f'<div class="wrap cmp-index"><header class="cmp-index-head"><h1>{Q(h1)}</h1>{intro}</header>'


def kategorie_pfad(cat, num=1, bestand=None):
    if num == 1 and bestand:
        return bestand
    return HUB + cat + '/' + (f'seite/{num}/' if num > 1 else '')


def seitennavi(cat, num, total, bestand=None):
    if total == 1:
        return ''
    links = []
    if num > 1:
        links.append(f'<a rel="prev" href="{kategorie_pfad(cat,num-1,bestand)}">Vorherige Seite</a>')
    links.append(f'<span aria-current="page">Seite {num} von {total}</span>')
    if num < total:
        links.append(f'<a rel="next" href="{kategorie_pfad(cat,num+1,bestand)}">Weitere Vergleiche</a>')
    return '<nav class="cmp-pages" aria-label="Vergleichsseiten">' + ''.join(links) + '</nav>'


def sitemap(routes):
    file = SITE/'sitemap.xml'
    raw = file.read_text(encoding='utf-8')
    tree = ET.fromstring(raw)
    old = {e.text for e in tree.iter('{'+XML_NS+'}loc')}
    missing = sorted({ORIGIN+r for r in routes}-old)
    for url in old:
        if url.startswith(ORIGIN+HUB) and url[len(ORIGIN):] not in routes:
            raise ValueError('Vorhandene Vergleichs-URL würde verwaisen: ' + url + '. Bestehende URL erhalten oder Migration ausdrücklich planen.')
    additions = ''.join(f'  <url><loc>{u}</loc></url>\n' for u in missing)
    return raw.replace('</urlset>', additions+'</urlset>')


def bauen():
    cats, products, articles = daten()
    start = lesen('start.json')
    highlights = [articles[route] for route in start['vergleiche'][:2]]
    pages = {}
    legacy = produktseiten(SITE,lesen,lokal,layout,ORIGIN)
    startcrumb = [('Startseite','/'),('Vergleiche',HUB)]
    intro = 'Welches Zubehör passt zu dir? Vergleiche Modelle nach Form, Ausstattung und Preisrahmen.'
    aktive_kategorien = {cat: cfg for cat, cfg in cats.items() if cat in products}
    zubehoer = {cat: cfg for cat, cfg in aktive_kategorien.items() if cfg.get('vergleichsuebersicht', True)}
    overview = [index_kopf('Zubehör im Vergleich', intro), '<div class="cmp-directory">']
    if len(zubehoer) > 1:
        overview.append(kategoriefilter(zubehoer))
    for cat, cfg in aktive_kategorien.items():
        items = [item for item in articles.values() if item['kategorie']==cat]
        items.sort(key=lambda x:(x.get('reihenfolge',99),x['kurztitel'].casefold()))
        gruppen = auswahlgruppen(cat, cfg, items)
        preislinks = auswahlnavigation(gruppen, cfg['name'])
        if cat in zubehoer:
            overview.append(vergleichsgruppe(cat, cfg, items, products[cat], gruppen))
        if not items:
            continue
        bestand = cfg.get('bestandsseite')
        catroute = kategorie_pfad(cat, bestand=bestand)
        catcrumb = startcrumb + [(cfg['name'], catroute)] if cat in zubehoer else [('Startseite','/'), ('Fertig-PCs', catroute)]
        total = (len(items) + PRO_SEITE-1)//PRO_SEITE
        for n in range(1,total+1):
            route = kategorie_pfad(cat,n,bestand)
            segment = items[(n-1)*PRO_SEITE:n*PRO_SEITE]
            desc = cfg['einleitung'] if n==1 else f'Weitere Vergleiche in der Kategorie {cfg["name"]}, Seite {n}.'
            suffix = '' if n==1 else f' – Seite {n}'
            crumbs = list(catcrumb)
            if n>1:
                crumbs.append((f'Seite {n}',route))
            contents = (index_kopf(cfg['h1']+suffix,desc)+preislinks+'<h2 class="sr-only">Vergleiche zur Auswahl</h2><div class="cmp-collection">'
                        +''.join(karte(it,products[cat],route) for it in segment)+'</div>'+seitennavi(cat,n,total,bestand)+'</div>')
            first = segment[0]
            share = first.get('bild',{}).get('src',products[cat][first['auswahl'][0]['produkt']]['bild'])
            if bestand and n == 1:
                slot_start = '<!-- pcscout:kategorie-vergleiche -->'
                end = '<!-- /pcscout:kategorie-vergleiche -->'
                old = legacy[bestand]
                if old.count(slot_start)!=1 or old.count(end)!=1:
                    raise ValueError('Vergleichsbereich im bestehenden Kategorieeinstieg fehlt: '+bestand)
                grid = ''.join(karte(it,products[cat],route) for it in segment)
                section = (f'<section class="wrap cmp-legacy" id="produktvergleiche"><h2>{Q(cfg["h1"])}</h2><div class="cmp-collection">'
                           +grid+'</div>'+seitennavi(cat,n,total,bestand)+'</section>')
                legacy[bestand] = old.split(slot_start)[0]+slot_start+lokal(section,route)+end+old.split(end)[1]
                continue
            pages[route] = layout(route,cfg['titel']+suffix,desc,crumbs,contents,share,
                                  liste=[(it['kurztitel'],ORIGIN+it['route']) for it in segment])
        for item in items:
            route = item['route']
            catalog = products[cat]
            models = [catalog[pick['produkt']] for pick in item['auswahl']]
            crumbs = catcrumb + [(item['kurztitel'],route)]
            share = item.get('bild',{}).get('src',models[0]['bild'])
            pages[route] = layout(route,item['titel'],item['beschreibung'],crumbs,artikel_inhalt(item,cfg,catalog),share,
                                  item=item,liste=[(p['name'],ORIGIN+route+'#'+p['anker']) for p in models])
    pages[HUB] = layout(HUB,'Zubehör im Vergleich',intro,startcrumb,
                        ''.join(overview)+'</div></div>', highlights[0]['bild']['src'], seitenstil=filterstil(zubehoer) if len(zubehoer) > 1 else '')
    ratgeber = sorted(redaktion.ratgeber_daten(lesen, check_slug), key=lambda item: item['reihenfolge'])
    if ratgeber:
        katalog = lesen('produkte/zubehoer.json')
        for item in ratgeber:
            route = item['route']
            crumbs = [('Startseite','/'), ('Ratgeber',redaktion.RATGEBER), (item['kurztitel'],route)]
            contents = artikel_inhalt(item, {}, katalog)
            pages[route] = layout(route, item['titel'], item['beschreibung'], crumbs, contents, item['bild']['src'], item=item)
        pages[redaktion.RATGEBER] = redaktion.ratgeber_uebersicht(
            SITE, ratgeber, lambda item: hero_bild(item, katalog, redaktion.RATGEBER, card=True), lokal
        )
    feature = ''.join(karte(it,products[it['kategorie']],'/') for it in highlights)
    home_section = ('<section class="cmp-home"><div class="wrap block"><div class="sect-head"><div><h2>Vergleiche</h2></div>'
                    '<a href="/vergleiche/" class="text-link">Alle Vergleiche</a></div><div class="cmp-collection">'+feature
                    +'</div></div></section>')
    home = legacy.pop('/')
    begin, end = '<!-- pcscout:vergleiche-start -->', '<!-- /pcscout:vergleiche-start -->'
    if home.count(begin)!=1 or home.count(end)!=1:
        raise ValueError('Vergleichsbereich in index.html fehlt.')
    home = home.split(begin)[0] + begin + '\n' + lokal(home_section,'/') + '\n' + end + home.split(end)[1]
    xml = sitemap(set(pages) | set(legacy))
    for route, output in {**legacy, **pages}.items():
        atomic_write(pfad(route),output)
    atomic_write(pfad('/'),home)
    atomic_write(SITE/'sitemap.xml',xml)
    print(f'{len(articles)} redaktionelle Vergleiche und {len(ratgeber)} neue Ratgeber.')

if __name__ == '__main__':
    bauen()
