"""Bestehende Angebots- und Budgetseiten aus gemeinsam genutzten Produktdaten versorgen."""
from datetime import date
from decimal import Decimal
from html import escape as q
import re

BUDGETS = [
    ('bis-1000-euro', 'Bis 1.000 €', Decimal(1000)),
    ('1000-bis-1500-euro', '1.000–1.500 €', Decimal(1500)),
    ('1500-bis-2000-euro', '1.500–2.000 €', Decimal(2000)),
    ('ab-2000-euro', 'Über 2.000 €', Decimal('Infinity')),
]
TEILE = {'grafikkarten':'Grafikkarten', 'ssds':'SSDs', 'arbeitsspeicher':'Arbeitsspeicher'}
MONATE = 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split()


def geld(angebot):
    zahl = format(Decimal(angebot['preis_euro']), ',.2f').translate(str.maketrans({',':'.', '.':','}))
    return ('ab ' if angebot.get('ab') else '') + zahl + ' €'


def datum(iso):
    d = date.fromisoformat(iso)
    return f'{d.day}. {MONATE[d.month-1]} {d.year}'


def einordnung(group, p):
    if group == 'pc-teile':
        key = p['kategorie']
        return key, TEILE[key]
    price = Decimal(p['preis_euro'])
    return next((slug,name) for slug,name,upper in BUDGETS if price <= upper)


def budgetfilter(seite, sub, route, lokal):
    # Das erste Element enthält das vorhandene Raster-Icon und den Link „Alle Budgets“.
    beginn = seite.index('<nav class="filters" aria-label="Preisbereiche">')
    ende_alle = seite.index('</a>', beginn) + len('</a>')
    ende = seite.index('</nav>', ende_alle)
    links = []
    for slug, name, _ in BUDGETS:
        attrs = 'class="chip selected" aria-current="page"' if slug == sub else 'class="chip"'
        links.append(f'<a {attrs} href="/gaming-pcs/{slug}/">{q(name)}</a>')
    return seite[:ende_alle] + lokal(''.join(links), route) + seite[ende:]


def karten(group, items, budgetberatung=False):
    cards = []
    for key,p in items:
        tag = einordnung(group,p)[1]
        shop = p['angebot']['shop']
        if group == 'gaming-pcs':
            lines = ''.join(f'<p><span class="spec-label">{q(k)}</span>{q(v)}</p>' for k,v in p['karte'].items())
            label = shop
        else:
            lines = f'<p>{q(shop)}</p><p>{q(p["karte"]["Technik"])}</p>'
            label = tag
        tags = ''.join(f'<span>{q(v)}</span>' for v in p['stichworte'])
        beratung = ''
        if budgetberatung:
            system = p['merkmale'].get('Betriebssystem', 'Keine Angabe')
            lines += f'<p><span class="spec-label">System</span>{q(system)}</p>'
            passt = p.get('passt', 'Einordnung auf der Angebotsseite.')
            abwaegen = p.get('abwägen', 'Lieferumfang beim Händler prüfen.')
            beratung = (f'<dl class="card-einordnung"><dt>Warum dieser PC?</dt><dd>{q(passt)}</dd>'
                        f'<dt>Vor dem Kauf</dt><dd>{q(abwaegen)}</dd></dl>')
        cards.append(f'<article class="offer-card" data-card data-price="{q(p["preis_euro"])}"><a class="card-main" href="/{group}/angebote/{key}/">'
                     f'<div class="card-photo"><img src="{q(p["kartenbild"])}" alt="" width="512" height="512" loading="lazy" decoding="async">'
                     f'<span class="budget-tag">{q(tag)}</span><span class="illustration">Symbolbild</span></div><div class="card-body">'
                     f'<div class="store">{q(label)}</div><h3>{q(p["kurz"])}</h3>{lines}<div class="specs">{tags}</div>{beratung}</div>'
                     f'<div class="card-foot"><div class="amount">{q(geld(p))}</div><span class="card-details">Details</span></div></a></article>')
    if not cards:
        return '<p class="empty">Für diese Auswahl liegt in dieser Ausgabe kein geprüftes Angebot vor.</p>'
    return '<div class="card-grid" data-cards>' + ''.join(cards) + '</div>'


def slot(html, k, value):
    start = '<!-- pcscout:angebot-'+k+' -->'
    end = '<!-- /pcscout:angebot-'+k+' -->'
    if html.count(start)!=1 or html.count(end)!=1:
        raise ValueError('Vorlage enthält keinen eindeutigen Bereich: '+k)
    return html.split(start)[0]+start+value+end+html.split(end)[1]


def kopf(group,p):
    a = p['angebot']
    affiliate = a.get('affiliate', False)
    rel = 'sponsored nofollow noopener' if affiliate else 'external noopener'
    cta = (f'<a class="btn btn-dark shop" href="{q(a["url"])}" rel="{rel}">'
           f'Zum Angebot bei {q(a["shop"])}</a>')
    if affiliate:
        cta += '<small class="affiliate-note">Werbelink</small>'
        if a['shop']=='Amazon':
            cta += '<small class="affiliate-note">Als Amazon-Partner verdiene ich an qualifizierten Verkäufen.</small>'
    gruppe = 'Fertig-PCs' if group=='gaming-pcs' else 'PC-Teile'
    offer = (f'<div class="price-box"><div class="big-price">{q(geld(p))}</div></div>{cta}'
             f'<div class="offer-meta"><span>Preisstand <time datetime="{p["geprueft"]}">{datum(p["geprueft"])}</time></span>'
             f'<span>{q(p["lieferinfo"])}</span></div>')
    if not p['aktiv']:
        offer = f'<p class="empty">Dieses Modell ist zurzeit nicht in unserer Angebotsauswahl. <a class="text-link" href="/{group}/">Aktuelle Auswahl ansehen</a>.</p>'
    return (f'<div class="detail-top"><figure class="product-figure"><img src="{q(p["bild"])}" alt="{q(p["alt"])}" '
            f'width="512" height="512" decoding="async"><figcaption>Symbolbild · Design und Ausstattung siehe Händler.</figcaption></figure>'
            f'<div class="buy-side"><div class="kicker"><span class="ticks" aria-hidden="true"></span>{gruppe} / {q(einordnung(group,p)[1])}</div>'
            f'<h1>{q(p["name"])}</h1><p class="detail-sub">{q(p["details"])}</p>{offer}</div></div>')


def produktseiten(site, lesen, lokal, layout, origin):
    groups = {k:lesen('angebote/'+k+'.json') for k in ['gaming-pcs','pc-teile']}
    woche = lesen('angebote/wochenansicht.json')
    reference = lesen('angebote/redaktionsstand.json')
    output = {}
    for group, data in groups.items():
        is_pc = group == 'gaming-pcs'
        available = []
        for key,p in data.items():
            if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',key):
                raise ValueError('Ungültige Angebots-URL: '+key)
            price = Decimal(p['preis_euro'])
            if not price.is_finite() or price<=0 or price!=price.quantize(Decimal('.01')):
                raise ValueError('Ungültiger Bruttopreis bei '+key)
            if not p['angebot']['url'].startswith('https://'):
                raise ValueError('Ungültiger Shop-Link bei '+key)
            for prop in ['bild','kartenbild']:
                if not (site/p[prop].lstrip('/')).is_file():
                    raise ValueError('Angebotsbild fehlt: '+p[prop])
            if p['aktiv']:
                available.append((key,p))
        available.sort(key=lambda kv:Decimal(kv[1]['preis_euro']))
        old = reference['gruppen'][group]
        changed = {key for key,p in data.items() if old.get(key)!=[p['preis_euro'],p['aktiv'],p['lieferinfo']]}
        old_missing = set(old)-data.keys()
        if old_missing:
            raise ValueError('Bestehende Angebots-URL erhalten. Ausverkaufte Modelle mit aktiv=false markieren: '+', '.join(sorted(old_missing)))
        historical = (f'<p class="availability-note">Die redaktionellen Beispiele beziehen sich auf den Vergleich vom '
                      f'{datum(reference["datum"])}. Aktuelle Angebotsdaten stehen bei den jeweiligen Modellen.</p>') if changed else ''
        subs = [b[0] for b in BUDGETS] if is_pc else list(TEILE)
        for sub in ['',*subs]:
            route = '/'+group+'/'+(sub+'/' if sub else '')
            html = (site/route.strip('/')/'index.html').read_text(encoding='utf-8')
            if is_pc:
                html = budgetfilter(html, sub, route, lokal)
            items = [(key,p) for key,p in available if not sub or einordnung(group,p)[0]==sub]
            budgetberatung = is_pc and sub in ('bis-1000-euro', '1000-bis-1500-euro')
            html = slot(html, 'liste', lokal(karten(group, items, budgetberatung), route))
            if '<!-- pcscout:angebot-stand -->' in html:
                html = slot(html,'stand',historical)
            output[route] = html
        for key,p in data.items():
            route = f'/{group}/angebote/{key}/'
            target = site/route.strip('/')/'index.html'
            sub, label = einordnung(group,p)
            subroute = f'/{group}/{sub}/'
            if target.is_file():
                html = target.read_text(encoding='utf-8')
            else:
                # Nur neue Angebote erhalten ein neu angelegtes Dokument.
                brand = 'Fertig-PCs' if is_pc else 'PC-Teile'
                title = p.get('seo_titel',p['name']+' – Ausstattung und Kaufempfehlung')
                desc = p.get('seo_beschreibung',p['details']+'. Ausstattung, Einordnung und Angebot bei PCScout.')
                body = ('<div class="wrap detail"><!-- pcscout:angebot-kopf --><!-- /pcscout:angebot-kopf -->'
                        '<div class="detail-bottom"><section><h2>Unsere Einschätzung</h2><!-- pcscout:angebot-stand --><!-- /pcscout:angebot-stand -->'
                        '<!-- pcscout:angebot-einordnung --><!-- /pcscout:angebot-einordnung --></section><section><h2>Ausstattung im Überblick</h2>'
                        '<!-- pcscout:angebot-fakten --><!-- /pcscout:angebot-fakten --></section></div></div>')
                crumbs = [('Startseite','/'),(brand,'/'+group+'/'),(label,subroute),(p['name'],route)]
                html = layout(route,title,desc,crumbs,body,p['bild'],item={'typ':'angebot'})
                html = html.replace('data-route="/vergleiche/" aria-current="location"','data-route="/vergleiche/"')
                html = html.replace(f'data-route="/{group}/">',f'data-route="/{group}/" aria-current="location">',1)
            html = slot(html,'kopf',lokal(kopf(group,p),route))
            facts = ''.join(f'<div><dt>{q(k)}</dt><dd>{q(v)}</dd></div>' for k,v in p['merkmale'].items())
            html = slot(html,'fakten','<dl class="fact-list">'+facts+'</dl>')
            html = slot(html,'stand',historical if key in old else '')
            paragraphs = []
            for index, paragraph in enumerate(p['einordnung']):
                style = ' class="availability-note"' if index else ''
                paragraphs.append(f'<p{style}>{q(paragraph)}</p>')
            copy = ''.join(paragraphs)
            html = slot(html,'einordnung',copy)
            if is_pc:
                # Reclassify navigation and its structured breadcrumb only when the price bracket changes.
                for before, before_label,_ in BUDGETS:
                    if before==sub:
                        continue
                    html = html.replace(f'href="../../{before}/">{before_label}</a>',f'href="../../{sub}/">{label}</a>')
                    html = html.replace(f'href="../../{before}/" class="text-link">Weitere PCs',f'href="../../{sub}/" class="text-link">Weitere PCs')
                    html = html.replace(f'"name":"{before_label}","item":"{origin}/gaming-pcs/{before}/"',f'"name":"{label}","item":"{origin}{subroute}"')
            output[route] = html
        if not is_pc:
            continue
        home = (site/'index.html').read_text(encoding='utf-8')
        picks = [k for k in woche['woche'] if k in data and data[k]['aktiv']]
        for key,_ in available:
            if len(picks)>=3:
                break
            if key not in picks:
                picks.append(key)
        home = slot(home,'liste',lokal(karten(group,[(k,data[k]) for k in picks]),'/'))
        primary = woche['fokus'] if woche['fokus'] in dict(available) else next(iter(picks),None)
        feature = ''
        if primary:
            pick = data[primary]
            feature = (f'<a class="focus-config" href="/gaming-pcs/angebote/{primary}/">'
                       f'<span class="focus-title"><small>Im Wochenvergleich · Symbolbild</small><b>{q(pick["kurz"])}</b></span>'
                       f'<strong class="focus-price">{q(geld(pick))}</strong>'
                       '<span class="circle-arrow" aria-hidden="true">→</span></a>')
        output['/'] = slot(home,'fokus',lokal(feature,'/'))
    return output
