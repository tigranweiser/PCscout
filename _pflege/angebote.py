"""Statische Kataloge, Detailseiten und Startseitenauswahl für PCScout."""
from datetime import date
from html import escape as q
import json
import leseansicht
import re

BUDGETS = [
    ('bis-1000-euro', 'Bis 1.000 €', 1000),
    ('1000-bis-1500-euro', '1.000–1.500 €', 1500),
    ('1500-bis-2000-euro', '1.500–2.000 €', 2000),
    ('ab-2000-euro', 'Über 2.000 €', None),
]
TEILE = {'grafikkarten':'Grafikkarten', 'ssds':'SSDs', 'arbeitsspeicher':'Arbeitsspeicher'}
PCS = 'gaming-pcs'
MONATE = ('Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August',
          'September', 'Oktober', 'November', 'Dezember')
GRUPPEN = {PCS:'Fertig-PCs', 'pc-teile':'PC-Teile'}
BEREICHE = {PCS:{s:t for s,t,_ in BUDGETS},'pc-teile':TEILE}
OFFENLEGUNG = 'Als Amazon-Partner verdiene ich an qualifizierten Verkäufen.'
GRID = ('<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">'
        + ''.join(f'<rect x="{x}" y="{y}" width="7" height="7" rx="1"/>' for x in (3,14) for y in (3,14)) + '</svg>')
BUCH = ('<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7">'
        '<path d="M3 5c3-1 6-.5 9 1.5C15 4.5 18 4 21 5v14c-3-1-6-.5-9 1.5C9 18.5 6 18 3 19Zm9 2v13"/></svg>')


def slot(html, k, value):
    start = '<!-- pcscout:angebot-'+k+' -->'
    end = '<!-- /pcscout:angebot-'+k+' -->'
    if html.count(start)!=1 or html.count(end)!=1:
        raise ValueError('Vorlage enthält keinen eindeutigen Bereich: '+k)
    return html.split(start)[0]+start+value+end+html.split(end)[1]


def geld(p):
    """Gerundeter Budgetrichtwert, kein vom Händler übernommener Angebotspreis."""
    return 'ab ca. ' + format(p['budget_ab_euro'], ',d').replace(',', '.') + ' €'


def filterleiste(group, sub=''):
    name = 'Preisbereiche' if group==PCS else 'Komponentenarten'
    choices = {'':'Alle Budgets' if group==PCS else 'Alle Teile', **BEREICHE[group]}
    links=[]
    for val, label in choices.items():
        attr = 'class="chip selected" aria-current="page"' if sub==val else 'class="chip"'
        href = '/'+group+'/'+(val+'/' if val else '')
        links.append(f'<a {attr} href="{href}">{"" if val else GRID}{q(label)}</a>')
    return f'<nav class="filters" aria-label="{name}">' + ''.join(links) + '</nav>'


def foto(p):
    return (f'<img src="{q(p["bild"])}" alt="{q(p["alt"])}" width="{p["breite"]}" height="{p["hoehe"]}" '
            'fetchpriority="high" decoding="async">')


def kartenfilter(group, sub='', *, offen=False):
    label = 'Budget wechseln' if group == PCS else 'Kategorie wechseln'
    expanded = 'true' if offen else 'false'
    return ('<div class="catalog-filter">'
            f'<button type="button" class="catalog-toggle" aria-controls="produktfilter" aria-expanded="{expanded}">{label}</button>'
            '<div id="produktfilter">' + filterleiste(group, sub) + '</div></div>')


def kartenhinweis(p, auswahl):
    """Einen Aufpreis nur für tatsächlich nebeneinander stehende Modelle ausgeben."""
    grund = p.get('passt', '')
    anderes = auswahl.get(p.get('kartenvergleich'))
    if anderes and p['karte'].get('GPU') and p['karte']['GPU'] == anderes['karte'].get('GPU'):
        differenz = anderes['budget_ab_euro'] - p['budget_ab_euro']
        if differenz > 0:
            name = anderes.get('linkname', anderes['kurz'])
            grund = f'Du bekommst dieselbe Grafikkarte wie beim {name} für rund {differenz} € weniger.'
    return ' '.join(x for x in (grund, p.get('abwägen')) if x)


def preiszeile(p):
    return '<span>ab ca.</span> ' + q(geld(p).removeprefix('ab ca. '))


def karten(group, items, startseite=False):
    """Daten für Kopf, Kurzinfo und die aufklappbare Ausstattung aus einem Modell lesen."""
    if not items:
        return '<p class="empty">Für diese Auswahl liegt in dieser Ausgabe kein geprüftes Angebot vor.</p>'
    auswahl = dict(items)
    titel = 'h3' if startseite else 'h2'
    cards = []
    for key, p in items:
        if group == PCS:
            ram, ssd = p['stichworte'][:2]
            kurz = [p['karte']['GPU'].split(' · ')[0], p['karte']['CPU'], ram.split(' GB')[0] + ' GB RAM']
            daten = [*p['karte'].items(), ('RAM', ram), ('SSD', ssd.removesuffix(' SSD')),
                     ('System', p['merkmale'].get('Betriebssystem', 'Keine Angabe'))]
        else:
            kurz = p['details'].split(' · ')
            daten = list(p['merkmale'].items())
        zeilen = ''.join(f'<div><dt>{q(k)}</dt><dd>{q(v)}</dd></div>' for k, v in daten)
        fakten = ' <i aria-hidden="true">·</i> '.join(f'<span>{q(s)}</span>' for s in kurz)
        hinweis = kartenhinweis(p, auswahl)
        text = f'<p>{q(hinweis)}</p>' if hinweis else ''
        name = q(p['kurz'])
        rolle = q(p.get('auswahlgrund') or p.get('einsatz') or BEREICHE[group][p['kategorie']])
        url = f'/{group}/angebote/{key}/'
        cards.append(
            f'<div class="choice-slot" data-card data-price="{p["budget_ab_euro"]}"><article class="choice">'
            f'<a class="photo" href="{url}" aria-label="{name} ansehen" tabindex="-1">'
            f'<img src="{q(p["kartenbild"])}" alt="" width="{p["breite"]}" height="{p["hoehe"]}" loading="lazy" decoding="async">'
            '<small>Symbolbild</small></a>'
            f'<div class="summary"><div class="role">{rolle}</div><{titel}><a href="{url}">{name}</a></{titel}>'
            f'<div class="price-line">{preiszeile(p)}</div></div>'
            f'<div class="why"><div class="basics">{fakten}</div>{text}</div>'
            f'<div class="rowend"><details><summary>Ausstattung<span class="sr"> von {name}</span></summary>'
            f'<dl>{zeilen}</dl></details><a class="gotopc" aria-label="Details zu {name}" href="{url}">Details</a></div>'
            '</article></div>')
    return ('<div class="choices" data-cards>' + ''.join(cards) + '</div>'
            '<p class="footnote">Die Preise sind gerundete Richtwerte. Den aktuellen Preis findest du beim Händler.</p>')


def datenstand(items):
    """Der älteste geprüfte PC bestimmt den gemeinsamen Stand der Auswahl."""
    return min(date.fromisoformat(p['geprueft']) for _, p in items)


def budgetvergleich(items, cfg):
    """Kompakter Datenvergleich aus denselben Modellangaben wie die Karten."""
    if not items:
        return ''
    pick = cfg.get('empfehlung')
    datum = datenstand(items).strftime('%d.%m.%Y')
    rows = []
    for key, p in sorted(items, key=lambda x: (x[0] != pick, x[1]['budget_ab_euro'])):
        specs = p['merkmale']
        pc = f'<a href="/gaming-pcs/angebote/{key}/">{q(p["kurz"])}</a>'
        if key == pick:
            pc += '<small>Unsere Empfehlung</small>'
        cells = [p['karte']['GPU'],p['karte']['CPU'],p['stichworte'][0],p['stichworte'][1],
                 specs.get('Betriebssystem','Keine Angabe'),geld(p)]
        row = ''.join(f'<td>{q(value)}</td>' for value in cells)
        link = (f'<a class="btn btn-dark shop" href="{q(p["angebot"]["url"])}" rel="sponsored nofollow noopener" '
                f'aria-label="Zum Angebot – {q(p["kurz"])} bei Amazon">Zum Angebot</a>'
                '<small class="affiliate">Werbelink</small>')
        rows.append(f'<tr><th scope="row">{pc}</th>{row}<td>{link}</td></tr>')
    heads = ''.join(f'<th scope="col">{h}</th>' for h in
                    ('Gaming-PC','Grafikkarte','Prozessor','RAM','SSD','Windows','Richtwert','Angebot'))
    return ('<section class="budget-compare"><h2>Die Gaming-PCs im direkten Vergleich</h2>'
            f'<p class="budget-stand">Datenstand: {datum} · Den aktuellen Preis findest du beim Händler.</p>'
            '<p class="budget-swipe">Wische seitlich, um alle Angaben zu sehen.</p>'
            '<div class="budget-table-scroll" tabindex="0" role="region" aria-label="Technische Daten und Angebote im Vergleich">'
            '<table class="budget-table" aria-label="Ausstattung der ausgewählten Gaming-PCs">'
            f'<thead><tr>{heads}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
            f'<p class="affiliate">{OFFENLEGUNG}</p></section>')


def platzcheck(data):
    rows=[]
    for slug,p in data.items():
        if not p['aktiv'] or p['kategorie']!='grafikkarten':
            continue
        length=re.fullmatch(r'(\d+) mm',p['merkmale'].get('Länge',''))
        if not length:
            continue
        mm=length[1]
        rows.append(f'<li data-length="{mm}"><a href="/pc-teile/angebote/{slug}/">{q(p["kurz"])}</a>'
                    f'<span>{mm} mm</span><strong></strong></li>')
    if not rows:
        return ''
    return ('<div class="gpu-check" hidden><label for="gpu-space">Platz im Gehäuse '
            '<output for="gpu-space"></output></label>'
            '<div id="gpu-measure">Miss vom hinteren Slotblech bis zum ersten Hindernis, etwa dem Frontlüfter.</div>'
            '<input type="range" id="gpu-space" min="180" max="350" value="235" step="1" aria-describedby="gpu-measure">'
            '<ul aria-live="polite" aria-atomic="true">'+''.join(rows)+'</ul>'
            '<small>Der Vergleich prüft nur die Länge. Plane auch Platz für Breite, Höhe, Stromstecker, Kabel und den Einbau ein.</small></div>')


def alternativlink(group,p,data):
    replacement=p.get('alternative')
    if not replacement or not data.get(replacement,{}).get('aktiv'):
        return f'<a class="text-link" href="/{group}/">Aktuelle {GRUPPEN[group]} ansehen</a>'
    ziel=f'/{group}/angebote/{replacement}/'
    name=q(data[replacement]["name"])
    if p['aktiv']:
        return ('<div class="method-line"><span class="store">Auch interessant</span>'
                f'<a href="{ziel}" class="text-link">{name} <span aria-hidden="true">→</span></a></div>')
    text=p.get('vergleich',{}).get(replacement)
    diff=f'<p class="pc-diff">{q(text)}</p>' if text else ''
    return (diff+f'<div class="method-line"><span class="store">{q(data[replacement]["kurz"])}</span>'
            f'<a href="{ziel}" class="btn btn-dark" aria-label="Alternative ansehen – {name}">'
            'Alternative ansehen <span aria-hidden="true">→</span></a></div>')


def detail(group,p,data):
    label=BEREICHE[group][p['kategorie']]
    if p['aktiv']:
        head=label
        a=p['angebot']
        akc=(f'<div class="price-line">{preiszeile(p)}</div>'
             f'<a class="btn btn-dark shop" href="{q(a["url"])}" rel="sponsored nofollow noopener" '
             f'aria-label="Zum Angebot – {q(p["kurz"])} bei Amazon">Zum Angebot</a> <small class="affiliate">Werbelink</small>'
             f'<div class="offer-meta"><span>Gerundeter Richtwert. Den aktuellen Preis inklusive Versand siehst du bei Amazon.</span>'
             f'<span>{OFFENLEGUNG}</span></div>')
        captions='Symbolbild · Das Produkt kann abweichen.'
        heading='Unsere Einschätzung' if group==PCS else 'Vor dem Einbau'
        paras=p['einordnung']
        nextlink=alternativlink(group,p,data)
    else:
        head='Archiv'
        akc=('<p class="availability-note">Dieses Modell gehört zu einer früheren Auswahl von PCScout.</p>'
             +alternativlink(group,p,data))
        captions='Symbolbild der früheren Konfiguration'
        heading=p.get('einordnung_titel','Die frühere Konfiguration')
        paras=p['einordnung']
        nextlink=''
    intro=''.join(f'<p>{q(t)}</p>' for t in paras)
    if p.get('ratgeber_link'):
        link=p['ratgeber_link']
        wort=q(link['text'])
        if intro.count(wort)!=1 or not re.fullmatch(r'/ratgeber/[a-z0-9-]+/',link['pfad']):
            raise ValueError('Ratgeberlink prüfen: '+p['anker'])
        intro=intro.replace(wort,f'<a class="text-link" href="{link["pfad"]}">{wort}</a>')
    details=p['details']
    if group==PCS:
        # Die beiden Speicherangaben bleiben aus dem jeweiligen Modell abgeleitet.
        ram=re.match(r'(\d+ GB)\b',p['stichworte'][0])
        if ram and re.search(r' · \d+ GB$',details):
            details+=f' Grafikspeicher · {ram[1]} RAM'
            details=details.replace(' GB','\u00a0GB').replace('GB RAM','GB\u00a0RAM')
    facts=''.join(f'<div><dt>{q(k)}</dt><dd>{q(v)}</dd></div>' for k,v in p['merkmale'].items())
    if group==PCS and p['aktiv']:
        intro+=('<p>Fehlt noch etwas für deinen Schreibtisch? Vergleiche '
                '<a class="text-link" href="/vergleiche/monitore/">Monitore</a>, '
                '<a class="text-link" href="/vergleiche/gaming-maeuse/">Mäuse</a> und '
                '<a class="text-link" href="/vergleiche/tastaturen/">Tastaturen</a> für deine Spiele.</p>')
    model_title=q(p['name'])
    back='Weitere Gaming-PCs'  if group==PCS else 'Weitere '+label
    return (f'<div class="wrap detail"><div class="detail-top"><figure class="catalog-figure">{foto(p)}'
            f'<figcaption>{captions}</figcaption></figure><div class="buy-side">'
            f'<div class="kicker"><span class="ticks" aria-hidden="true"></span>{GRUPPEN[group]} / {q(head)}</div>'
            f'<h1>{model_title}</h1><p class="detail-sub">{q(details)}</p>{akc}</div></div>'
            f'<div class="detail-bottom"><section><h2>{q(heading)}</h2>{intro}{nextlink}</section>'
            f'<section><h2>Ausstattung im Überblick</h2><dl class="fact-list">{facts}</dl>'
            f'<a class="text-link" href="/{group}/{p["kategorie"]}/">{back} ansehen</a></section></div></div>')


def beratung(group,sub,cfg,data):
    # Fallende oder steigende Preisgruppen dürfen keine falschen Tipps hinterlassen.
    current=all(k in data and data[k]['aktiv'] and data[k]['kategorie']==sub for k in cfg['bezugsmodelle'])
    parts=[]
    if current:
        for i,(h,*paragraphs) in enumerate(cfg['abschnitte']):
            text=''.join('<p>'+t+'</p>' for t in paragraphs)
            if sub=='grafikkarten' and i==0:
                # Das statische Beispiel bleibt erhalten, auch wenn das Skript nicht lädt.
                parts.append('<section id="platzcheck"><h2>'+q(h)+'</h2>'+platzcheck(data)+text+'</section>')
            else:
                parts.append('<section><h2>'+q(h)+'</h2>'+text+'</section>')
    elif sub=='grafikkarten':
        parts.append('<section id="platzcheck"><h2>Welche Karte passt ins Gehäuse?</h2>'+platzcheck(data)
                     +'<p>Vergleiche die Kartenlänge mit dem Abstand vom Slotblech bis zum ersten Hindernis. Plane etwas Spielraum für den Einbau ein.</p></section>')
    elif group!='gaming-pcs':
        parts.append('<section><h2>Was passt in deinen Rechner?</h2><p>Prüfe vor der Bestellung, ob die Maße und Anschlüsse zu deinem System passen. Die genauen Modellnummern findest du bei den technischen Daten.</p></section>')
    else:
        parts.append('<section><h2>Was gehört zum Budget?</h2><p>Plane Geld für einen <a href="/vergleiche/monitore/">Monitor</a> und das '
                     '<a href="/vergleiche/">passende Zubehör</a> ein. Vergleiche anschließend Grafikkarte, Speicher und Anschlüsse der PCs.</p></section>')
    if group == PCS and sub and current and cfg.get('faq'):
        faqs = ''.join(f'<details class="budget-question"><summary><h3>{q(question)}</h3></summary><p>{answer}</p></details>'
                       for question, answer in cfg['faq'])
        parts.append('<section class="budget-faq"><h2>Häufige Fragen</h2>'+faqs+'</section>')
    guide,label=cfg['ratgeber']
    return ('<div class="prose budget-advice">'+''.join(parts)
            +'<p class="comparison-method">Wir vergleichen die angegebenen technischen Daten. Eigene Leistungsmessungen liegen uns für diese Auswahl nicht vor. '
             '<a href="/so-vergleichen-wir/">So vergleicht PCScout</a>.</p></div>'
            f'<aside class="related-line">{BUCH}<div><span class="store">Passender Ratgeber</span>'
            f'<a href="/ratgeber/{guide}/" class="text-link">{q(label)}</a></div></aside>')


def validieren(group,data,site,registry):
    missing=set(registry['urls'][group])-data.keys()
    if missing:
        raise ValueError('Bestehende URL erhalten. Bisherige Modelle mit aktiv=false markieren: '+str(sorted(missing)))
    seen=set()
    for key,p in data.items():
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',key) or p['anker']!=key:
            raise ValueError('Slug und Anker prüfen: '+key)
        if p['kategorie'] not in BEREICHE[group]:
            raise ValueError('Unbekannte Produktgruppe: '+key)
        for k in ['bild','kartenbild']:
            if not (site/p[k].lstrip('/')).is_file():
                raise ValueError('Fehlendes Bild: '+p[k])
        if not p['aktiv']:
            continue
        date.fromisoformat(p['geprueft'])
        budget = p.get('budget_ab_euro')
        if type(budget) is not int or budget <= 0:
            raise ValueError('Planungsbudget in ganzen Euro prüfen: '+key)
        if group == PCS and next(slug for slug, _, limit in BUDGETS if limit is None or budget <= limit) != p['kategorie']:
            raise ValueError('Planungsbudget und Preisbereich passen nicht zusammen: '+key)
        if not re.fullmatch(r'B[A-Z0-9]{9}',p['asin']) or p['quelle']['url']!='https://www.amazon.de/dp/'+p['asin']:
            raise ValueError('ASIN und Produktquelle prüfen: '+key)
        a=p['angebot']
        if not a.get('affiliate') or a['shop']!='Amazon' or not re.fullmatch(r'https://link\.amazon/[a-zA-Z0-9]+',a['url']):
            raise ValueError('Amazon-Partnerlink fehlt: '+key)
        if a['url'] in seen or p['asin'] in seen:
            raise ValueError('Doppelter Link oder doppelte ASIN: '+key)
        seen.update((a['url'],p['asin']))


def wochenliste(home, items, origin):
    """Die sichtbaren Wochenkarten in derselben Reihenfolge als ItemList ausgeben."""
    marker = '<script type="application/ld+json" id="seiten-schema">'
    if home.count(marker) != 1:
        raise ValueError('Eindeutiges Startseiten-Schema fehlt.')
    davor, raw = home.split(marker)
    raw, danach = raw.split('</script>', 1)
    schema = json.loads(raw)
    graph = schema['@graph']
    seite = next(e for e in graph if e.get('@id') == origin + '/#seite')
    liste = origin + '/#wochen-pcs'
    graph[:] = [e for e in graph if e.get('@id') != liste]
    if items:
        graph.append({'@type':'ItemList', '@id':liste, 'name':'Fertig-PCs der Woche',
                      'numberOfItems':len(items), 'itemListElement':[
                          {'@type':'ListItem', 'position':i, 'name':p['kurz'],
                           'url':f'{origin}/gaming-pcs/angebote/{key}/'}
                          for i,(key,p) in enumerate(items,1)]})
        seite['mainEntity'] = {'@id':liste}
    elif seite.get('mainEntity') == {'@id':liste}:
        del seite['mainEntity']
    raw = json.dumps(schema, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')
    return davor + marker + raw + '</script>' + danach


def produktseiten(site,lesen,lokal,layout,origin):
    week=lesen('angebote/wochenansicht.json')
    registry=lesen('angebote/redaktionsstand.json')
    themes=lesen('angebote/seiten.json')
    output={}
    for group,heading in GRUPPEN.items():
        data=lesen('angebote/'+group+'.json')
        if group==PCS:
            archiv=lesen('angebote/archiv.json')
            if set(archiv).intersection(data) or any(p['aktiv'] for p in archiv.values()):
                raise ValueError('Archiv und aktuelle PC-Modelle müssen getrennt bleiben.')
            data.update(archiv)
        validieren(group,data,site,registry)
        active={k:p for k,p in data.items() if p['aktiv']}
        active=dict(sorted(active.items(),key=lambda entry:entry[1]['budget_ab_euro']))
        first=[('Startseite','/'),(heading,'/'+group+'/')]
        for sub in ['',*BEREICHE[group]]:
            route='/'+group+'/'+(sub+'/' if sub else '')
            items=[(k,p) for k,p in active.items() if not sub or p['kategorie']==sub]
            crumbs=first+([(BEREICHE[group][sub],route)] if sub else [])
            cfg=themes[sub or group]
            sort=('<label class="sort" hidden>Sortierung <select data-sort>'
                  '<option value="price-up">Preis aufsteigend</option><option value="price-down">Preis absteigend</option>'
                  '</select></label>') if group!=PCS and len(items)>1 else ''
            budgetseite=group==PCS and bool(sub)
            style='<link rel="stylesheet" href="/assets/kaufhilfe.css">' if sub=='grafikkarten' else ''
            if budgetseite:
                style+='<link rel="stylesheet" href="/assets/budget.css">'
                style+='<link rel="stylesheet" href="/assets/budget-balken.css">'
                style+='<script defer src="/assets/budget-balken.js"></script>'
            if sub=='grafikkarten':
                style+='<script defer src="/assets/gehaeuse.js"></script>'
            style+='<link rel="stylesheet" href="/assets/produktkarten.css">'
            classes='wrap listing newgrid'+(' budget-page' if budgetseite else '')
            intro=f'<p>{q(cfg["einstieg"])}</p>' if cfg["einstieg"] else ''
            body=(f'<div class="{classes}"><div class="titleblock"><h1>{q(cfg["h1"])}</h1>{intro}</div>'
                  f'<div class="listing-controls">{kartenfilter(group, sub, offen=group==PCS and not sub)}{sort}</div>'
                  +karten(group,items)+(budgetvergleich(items,cfg) if budgetseite else '')
                  +beratung(group,sub,cfg,data))
            if budgetseite:
                body=leseansicht.kaufberatung(body,sub)
            if group==PCS and not sub:
                earlier=''.join(f'<li><a href="/{group}/angebote/{k}/">{q(p["name"])}</a></li>' for k,p in data.items() if not p['aktiv'])
                if earlier:
                    body+='<details class="catalog-archive affiliate"><summary>Frühere PC-Modelle</summary><ul>'+earlier+'</ul></details>'
            body+='</div>'
            if group==PCS and not sub:
                body+='<!-- pcscout:kategorie-vergleiche --><!-- /pcscout:kategorie-vergleiche -->'
            ogbild=items[0][1]['bild'] if items else '/assets/img/hero.webp'
            html_titel = None
            if budgetseite and items and cfg.get('titel_mit_stand'):
                stand = datenstand(items)
                html_titel = f'{cfg["titel_mit_stand"]} – {MONATE[stand.month-1]} {stand.year}'
            output[route]=layout(route,cfg['titel'],cfg['beschreibung'],crumbs,body,ogbild,seitenstil=style,
                                 liste=[(p['name'],f'{origin}/{group}/angebote/{k}/') for k,p in items],
                                 html_titel=html_titel)
        for k,p in data.items():
            route=f'/{group}/angebote/{k}/'
            sub=p['kategorie']
            crumbs=first+([(BEREICHE[group][sub],f'/{group}/{sub}/')] if p['aktiv'] else [])+[(p['kurz'],route)]
            output[route]=layout(route,p['seo_titel'],p['seo_beschreibung'],crumbs,detail(group,p,data),p['bild'],item={'typ':'angebot'},
                                 seitenstil='<link rel="stylesheet" href="/assets/produktkarten.css">' +
                                            ('<link rel="stylesheet" href="/assets/kaufhilfe.css">' if p.get('vergleich') else ''))
        if group!=PCS:
            continue
        home=(site/'index.html').read_text(encoding='utf-8')
        keys=list(dict.fromkeys([k for k in week["woche"] if k in active]+list(active)))[:3]
        wochen_pcs = [(k,data[k]) for k in keys]
        home=slot(home,'liste',lokal(karten(group,wochen_pcs,startseite=True),'/'))
        home=wochenliste(home,wochen_pcs,origin)
        primary=week['fokus'] if week['fokus'] in active else next(iter(keys),None)
        feature = '<picture><source media="(max-width: 640px)" srcset="assets/img/hero-small.webp"></source><img src="assets/img/hero.webp" height="800" width="1200" alt="Schwarzer Gaming-Tower mit Glaswand und limettengrün beleuchteten Lüftern" fetchpriority="high"></picture>'
        if primary:
            pick = data[primary]
            feature = (f'<a class="focus-config" href="/gaming-pcs/angebote/{primary}/" '
                       f'aria-label="Zum Wochenmodell {q(pick["kurz"])} (Symbolbild)">{feature}</a>')
        home=slot(home,'fokus',lokal(feature,'/'))
        home=slot(home,'filter',lokal(kartenfilter(PCS),'/'))
        output['/']=home
    return output
