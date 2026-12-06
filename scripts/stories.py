"""Generate stable, source-linked examples from the same edition as the explorer."""
from html import escape as h
from urllib.parse import quote,urlencode
import gzip,json

BASE='https://coolcode.ca/cloud-ledger/'
SOURCE='https://open.canada.ca/data/en/dataset/d8f85d91-7dec-4fd1-8055-483b77225d8b'
STORIES=[
 ('statcan-azure','statcan','000013769','How did a $41.6 million Azure contract reach $114.8 million?',
  'Statistics Canada linked the service to the census, the Labour Force Survey and the Consumer Price Index.',
  'Two amendments raised the original value by $32,121,303.16 and $41,079,398.50 through 2025–26 Q4. Only the first filing names Azure. Searching the product alone misses both changes.'),
 ('copilot-music','dfatd-maecd','7477759','Why does a music delegation turn up in a Copilot search?',
  'The clue is in the French comment on a Global Affairs Canada filing for Queensland Music Network.',
  'The English comment describes a business program for a Canadian music delegation to BIGSOUND 2026. In the December 6, 2026 download, the French comment begins with the words “Copilot said”. That phrase explains the search match. The filing gives no evidence that the $25,562.81 was for software and cannot establish how the comment was written. Compare the two languages below. The live record may be corrected later.'),
 ('crtc-openai','crtc','25-0241','Who supplied the CRTC’s OpenAI service?',
  'The CRTC named OpenAI in its description and Microsoft as the supplier. A later filing reduced the value.',
  'The first row describes a Microsoft Azure OpenAI cloud service. The next row reports a reduction of $14,292.86. Notice the original value changes by one cent between the filings. We keep both figures as published. These rows do not say how people used the service.'),
 ('library-aws','lac-bac','5Z011-26-0028','Why does the same AWS purchase appear five times?',
  'Library and Archives Canada reported an original contract and four changes in a single quarter.',
  'In 2025–26 Q1 the library reported an original $37,941.75 and four increases. The largest resulting value was $187,639.20. Adding the full value from each filing would repeatedly count earlier amounts. Within a quarter we sort by reference, which may differ from the order of events.'),
]

def money(n):
    if n is None:return 'Unavailable'
    return ('−' if n<0 else '')+f'${abs(n)//100:,}.{abs(n)%100:02d}'

def period(p):return p[:4]+'–'+p[7:9]+' '+p[-2:]

def load(stage):
    directory=stage/'data'
    meta=json.loads((directory/'index.json').read_text())
    rows=[]
    for name in meta.pop('files'):
        path=directory/name
        rows.extend(json.loads(gzip.decompress(path.read_bytes())))
        path.unlink()
    if len(rows)!=meta['count'] or any(len(r)!=len(meta['fields']) for r in rows):
        raise ValueError('Incomplete disclosure edition')
    raw=json.dumps(dict(meta,rows=rows),ensure_ascii=False,separators=(',',':')).encode()
    (directory/'contracts.json').write_bytes(raw)
    (directory/'edition.gz').write_bytes(gzip.compress(raw,mtime=0))
    return meta,rows

def filing(r,largest):
    url='https://search.open.canada.ca/contracts/record/'+quote(r[2]+','+r[7],safe='')
    french=url.replace('search.open.canada.ca/contracts','rechercher.ouvert.canada.ca/contrats')
    kind={'C':'Contract','A':'Amendment','SOSA':'Standing offer or supply arrangement'}.get(r[3],r[3])
    width=max(0,r[6] or 0)*100/largest
    comments=''.join('<p>'+h(x)+'</p>' for x in (r[10],r[13],r[14]) if x)
    fr=''.join('<p lang="fr">'+h(x)+'</p>' for x in r[15:18] if x)
    opened=' open' if r[7]=='C-2026-2027-Q2-00474' else ''
    return f"""<article class="record"><strong>{period(r[0])} · {h(kind)}</strong><h3>{h(r[9])}</h3>
    <div class="track"><i class="fill" style="width:{width:.4f}%"></i></div>
    <p class="money">Contract value at disclosure · {money(r[6])}</p>
    <p>Original value · {money(r[4])} {(' · Signed change · '+money(r[5])) if r[3]=='A' else ''}</p>
    <details{opened}><summary>Read both languages</summary><strong>English</strong>{comments}<strong>Français</strong>{fr}</details>
    <a href="{url}">Federal filing {h(r[7])} ↗</a> · <a href="{french}" hreflang="fr">French filing ↗</a></article>"""

def write(stage,meta,rows):
    urls=[BASE];cards=[]
    for slug,dept,code,title,intro,lesson in STORIES:
        subset=sorted((r for r in rows if r[2]==dept and r[8]==code),key=lambda r:(r[0],r[7]))
        if not subset:raise ValueError('Review missing example '+slug)
        path='stories/'+slug+'/'
        urls.append(BASE+path)
        target=stage/path;target.mkdir(parents=True)
        params=h(urlencode(dict(dept=dept,id=code,order='old')))
        largest=max([1]+[r[6] or 0 for r in subset])
        records=''.join(filing(r,largest) for r in subset)
        (target/'index.html').write_text(f"""<!doctype html><html lang="en-CA"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(title)} · Cloud Ledger</title>
<meta name="description" content="{h(intro)}"><link rel="canonical" href="{BASE+path}"><link rel="stylesheet" href="../../style.css">
<script defer src="/assets/tool-metrics.js" referrerpolicy="no-referrer"></script></head><body data-tool="cloud-ledger">
<header><nav><a href="../../">← Cloud Ledger</a><a href="https://coolcode.ca/">CoolCode</a></nav></header>
<main class="story"><h1>{h(title)}</h1><p>{h(intro)}</p><p>{h(lesson)}</p>
<a class="action" href="../../?{params}#records">Explore these records</a>
<section class="paper"><h2>{h(meta['departments'][dept])}</h2><p>Procurement ID {h(code)} · {len(subset)} matching filings in the saved selection, checked {meta['retrieved']}.</p>
<p>Each bar shows the contract value reported at that point, in Canadian dollars. Values can repeat. The filings do not show payments.</p>{records}</section>
<p><a href="{SOURCE}">Federal disclosure source</a> · <a href="../../#method">Coverage and matching</a> · Contains information licensed under the <a href="https://open.canada.ca/en/open-government-licence-canada">Open Government Licence – Canada</a>.</p>
<h2>Follow another contract</h2>{''.join('<p><a href="../'+s+'/">'+h(t)+'</a></p>' for s,_,_,t,_,_ in STORIES if s!=slug)}</main></body></html>""")
        cards.append(f'<a href="./{path}"><strong>{h(title)}</strong><span>{h(intro)}</span></a>')
    (stage/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+url+'</loc></url>' for url in urls)+'</urlset>\n')
    named=sum(r[18] for r in rows);text=sum(bool(r[12]) for r in rows)
    groups=len({r[1] for r in rows if r[18]})
    return {'STORIES':''.join(cards),'EDITION':f"{len(rows):,} filings · {len(meta['departments'])} institutions · {period(meta['firstPeriod'])} to {period(meta['latestPeriod'])} · Checked {meta['retrieved']}",
            'BASIS':f"We checked {meta['scanned']:,} source rows. Within the reporting window, {named:,} matched one of {groups} supplier families and {text:,} mentioned tracked wording. The two searches overlap. Searching the wording added {len(rows)-named:,} filings beyond the supplier list. Each source row appears once."}
