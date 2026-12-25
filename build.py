"""Builds index.html from every file in editions/. Newest edition is shown first."""
import json,glob,html,random,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
e=lambda s:html.escape(str(s),quote=True)
eds=[json.load(open(f,encoding='utf-8')) for f in sorted(glob.glob('editions/*.json'),reverse=True)]
doi=lambda d:'https://doi.org/'+d
def cells():
    r=random.Random(7);o=[];pts=[]
    while len(pts)<95:
        x,y,s=r.uniform(-10,1210),r.uniform(-10,250),r.uniform(15,30)
        if all((x-a)**2+(y-b)**2>(.86*(s+c))**2 for a,b,c in pts): pts.append((x,y,s))
        elif r.random()<.002: break
    for x,y,s in pts:
        a=r.uniform(0,180);n=s*r.uniform(.6,.76)
        o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.0f})"><ellipse rx="{s:.1f}" ry="{s*.9:.1f}" class="cy"/><ellipse rx="{n:.1f}" ry="{n*.86:.1f}" class="nu"/><circle cx="{n*.3:.1f}" cy="{-n*.25:.1f}" r="{n*.15:.1f}" class="no"/><circle cx="{-n*.35:.1f}" cy="{n*.2:.1f}" r="{n*.12:.1f}" class="no"/></g>')
    return '<svg class="cells" viewBox="0 0 1200 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'+''.join(o)+'</svg>'
MON='January February March April May June July August September October November December'.split()
def added(i):
    if not i.get('entered'): return ''
    y,m,d=i['entered'].split('-');return f'Added to PubMed {int(d)} {MON[int(m)-1]}. '
def item(i):
    pre=' class="pre"' if i['kind']=='Preprint' else ''
    k='Preprint, not peer reviewed' if pre else i['kind']
    return f'''<article><p class="meta"><b{pre}>{e(k)}</b> {e(i['tag'])}</p><h3>{e(i['title'])}</h3><p>{e(i['result'])}</p>
<dl><dt>Why it matters</dt><dd>{e(i['why'])}</dd><dt>Limitation</dt><dd>{e(i['limit'])}</dd></dl>
<p class="src">{e(i['authors'])+'. ' if i.get('authors') else ''}<a href="{doi(i['doi'])}">{e(i['paper'])}</a><br><i>{e(i['journal'])}</i>. {added(i)}Read: {e(i['basis'].lower())}.</p></article>'''
def edition(d,first):
    L=d['lead'];g=''
    second=f' · <a href="{e(L["url2"])}">{e(L["source2"])}</a>' if L.get('url2') else ''
    for name in dict.fromkeys(i['group'] for i in d['items']):
        g+=f'<h2>{e(name)}</h2><div class="grid">'+''.join(item(i) for i in d['items'] if i['group']==name)+'</div>'
    news='<h3>Other regulatory decisions</h3>'+''.join(f'<p>{e(n[0])} <a href="{e(n[1])}">{e(n[2])}</a></p>' for n in d['news']) if d.get('news') else ''
    li=lambda v:''.join(f'<li><a href="{doi(x[3])}">{e(x[1])}</a><span>{e(x[4])+', ' if len(x)>4 and x[4] else ''}<i>{e(x[2])}</i>. {e(x[0])}</span></li>' for x in v)
    also=li(d['also']);jr=f'<div><h2>More from the leading journals</h2><ul>{li(d["journals"])}</ul></div>' if d.get('journals') else ''
    tr=''.join(f'<li><a href="https://clinicaltrials.gov/study/{e(x[0])}">{e(x[1])}</a><span>{e(x[0])}. {e(x[2])}</span></li>' for x in d['trials'])
    return f'''<section class="edition" id="e-{e(d['date'])}"{'' if first else ' hidden'}>
<div class="lead"><div class="in"><p>Edition of {e(d['label'])}, covering {e(d['period'])}</p><h2>{e(L['title'])}</h2><p>{e(L['text'])}</p><p><a href="{e(L['url'])}">{e(L['source'])}</a>{second}</p>{news}</div></div>
<div class="in">{g}<div class="two">{jr}<div><h2>Also seen this week</h2><ul>{also}</ul></div></div><div><div><h2>Newly registered trials</h2><ul>{tr}</ul><p class="note">{e(d['note'])}</p></div></div></div></section>'''
opts=''.join(f'<option value="e-{e(d["date"])}">{e(d["label"])}</option>' for d in eds)
page=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Lymphoma and CAR T watch</title>
<meta name="claude:search" content="A weekly literature watch on lymphoma, CLL and CAR T cells. It summarises up to 15 key papers with results, relevance and limitations, then lists other papers and newly registered trials. White page with a violet and pink header drawn like a stained tissue slide. Also a research digest or journal round-up, with past editions in a menu.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,400;7..72,600&family=Source+Sans+3:ital,wght@0,400;0,600;1,400&display=swap">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#15111f);--ink:light-dark(#1d1730,#ece8f5);--soft:light-dark(#5b5270,#b5abc9);--vio:light-dark(#46307f,#c0aef5);--pink:light-dark(#b3245c,#ff8fb5);--line:light-dark(#d9d2e6,#3a3150);--field:light-dark(#fbe3ec,#2c1a30)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 "Source Sans 3",system-ui,sans-serif;overflow-x:clip}}
[hidden]{{display:none!important}}
.in{{max-width:1180px;margin:auto;padding-inline:max(5vw,16px)}}
h1,h2,h3{{font-family:Literata,Georgia,serif;font-weight:600;line-height:1.15;margin:0;text-wrap:balance}}
h1{{font-size:clamp(34px,5vw,52px);line-height:1.05}}h2{{font-size:28px;margin:44px 0 6px}}h3{{font-size:21px;line-height:1.25}}
a{{color:var(--vio);text-underline-offset:3px}}a:focus-visible,select:focus-visible{{outline:3px solid var(--pink);outline-offset:2px}}
.cells{{display:block;width:100%;height:clamp(130px,20vw,230px);background:#f3b3cb}}
.cy{{fill:#eb93b5;stroke:#f9d3e0;stroke-width:1.5}}.nu{{fill:#5a3f97}}.no{{fill:#35225f}}
header .in{{padding-block:26px;display:flex;flex-wrap:wrap;gap:16px 40px;align-items:end;justify-content:space-between}}
header p{{margin:8px 0 0;color:var(--soft);max-width:60ch}}
label{{font-size:15px;color:var(--soft)}}select{{display:block;font:16px "Source Sans 3",system-ui,sans-serif;min-height:44px;padding:0 12px;margin-top:4px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}}
.lead{{background:var(--field)}}.lead .in{{padding-block:28px}}.lead h2{{margin:6px 0 10px;font-size:clamp(25px,3.4vw,34px)}}.lead p{{margin:0 0 10px;max-width:75ch}}.lead h3{{margin:20px 0 6px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,430px),1fr));column-gap:48px}}
article{{border-top:1px solid var(--line);padding:20px 0 24px}}article p{{margin:8px 0}}
.meta{{font-size:15px;color:var(--soft)}}.meta b{{color:var(--vio);margin-right:8px}}.meta b.pre{{color:var(--pink)}}
dl{{margin:12px 0}}dt{{font-weight:600}}dd{{margin:0 0 8px}}.src{{font-size:15px;color:var(--soft)}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,430px),1fr));column-gap:48px}}
ul{{list-style:none;padding:0;margin:10px 0}}li{{border-top:1px solid var(--line);padding:10px 0}}li span{{display:block;font-size:15px;color:var(--soft)}}
.note{{color:var(--soft)}}footer{{border-top:1px solid var(--line);margin-top:40px;color:var(--soft);font-size:15px}}footer .in{{padding-block:20px 36px}}footer p{{max-width:80ch}}
</style></head><body>
{cells()}
<header><div class="in"><div><h1>Lymphoma and CAR T watch</h1><p>Up to 15 papers a week on lymphoma, CLL and CAR T cells, chosen for trial design, resistance biology, biomarkers and cell engineering.</p></div>
<label for="ed">Edition<select id="ed">{opts}</select></label></div></header>
<main>{''.join(edition(d,n==0) for n,d in enumerate(eds))}</main>
<footer><div class="in"><p>Sources: PubMed (by entry date, with a dedicated check of the leading general, haematology and oncology journals), bioRxiv, medRxiv and ClinicalTrials.gov. Case reports are excluded, and small case series appear only in the lists. Items are selected and summarised by AI, mostly from abstracts, so check the original paper before relying on a figure. For research use, not medical advice.</p></div></footer>
<script>{{const s=document.getElementById('ed'),all=[...document.querySelectorAll('.edition')];
const show=id=>{{if(!all.some(x=>x.id===id))id=all[0].id;all.forEach(x=>x.hidden=x.id!==id);s.value=id}};
s.addEventListener('change',()=>{{show(s.value);try{{history.replaceState(null,'','#'+s.value)}}catch{{}}}});
addEventListener('hashchange',()=>show(location.hash.slice(1)));show(location.hash.slice(1))}}</script>
</body></html>'''
open('index.html','w',encoding='utf-8',newline='\n').write(page)
print('built',len(eds),'edition(s),',len(page),'bytes')
