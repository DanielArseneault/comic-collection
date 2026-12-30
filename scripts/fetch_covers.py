import openpyxl, re, json, subprocess, os, sys, urllib.request, ssl
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
BASE=Path("workspace/comic-collection"); COVERS=BASE/"covers"; COVERS.mkdir(parents=True,exist_ok=True)
SRC="workspace/user/files/1D77CAAA-9451-4DAA-8D52-34B11426F08B-Comic Collection.xlsx"
FIX=[("Origial","Original"),("Warriers","Warriors"),("Gargolye","Gargoyle"),("Soloman","Solomon"),("Manhatten","Manhattan"),("Conquerer","Conqueror"),("Kitty Pride","Kitty Pryde"),("Spiderman","Spider-Man"),("Spider Man","Spider-Man"),("GI Joe","G.I. Joe"),("GI Combat","G.I. Combat"),("'mazing man","'Mazing Man")]
def clean(s):
    for a,b in FIX: s=s.replace(a,b)
    return s
def first_issue(no):
    if no is None: return ""
    s=str(no).strip()
    if s=="44573": return "1"
    m=re.search(r'\d+',s)
    return m.group(0) if m else s
def display_no(no):
    if no is None: return ""
    s=str(no).strip()
    if s=="44573": return "1-12"
    return s
def est_count(no):
    if no is None: return 1
    s=display_no(no); total=0
    for part in s.split(','):
        part=part.strip(); m=re.match(r'^(\d+)-(\d+)$',part)
        if m: total+=int(m.group(2))-int(m.group(1))+1
        else: total+=1
    return total

wb=openpyxl.load_workbook(SRC,data_only=True)
rows=[r for r in list(wb.active.iter_rows(values_only=True))[1:] if r[4]]
entries=[]
for i,r in enumerate(rows):
    box,qty,pub,no,series,notes=r
    series=str(series).strip()
    # search publisher corrections
    spub=pub or ""
    if "Punisher (1985)" in series: spub="Marvel"
    if "Crisis on Infinite Earths" in series and pub=="Marvel": spub="DC"
    if "Uncanny X-Men and the New Teen Titans" in series: spub="Marvel DC"
    title_search=re.sub(r'\((?:four|five|six|seven|eight|twelve|three|two)[^)]*\)','',clean(series),flags=re.I)
    title_search=re.sub(r',?\s*(four|five|six|seven|eight|twelve|three|two)[ -](part|issue)[^,]*','',title_search,flags=re.I).strip(' ,-')
    entries.append(dict(id=i+1,box=box,qty=qty,publisher=pub or "Marvel/DC",search_publisher=spub,
        issues=display_no(no),series=series,series_clean=clean(series),notes=notes or "",
        first_issue=first_issue(no),est_issues=est_count(no),title_search=title_search))

STOP=set("the of and a an in on to vs featuring special annual edition".split())
def keywords(e):
    words=re.findall(r"[a-z0-9']+",e['title_search'].lower())
    return [w for w in words if w not in STOP and len(w)>2]
PREF_DOMAINS=[("comics.org",30),("comicvine",28),("static.wikia",24),("mycomicshop",22),("heritagestatic",18),("heritage",18),("ebayimg",12),("picclick",8),("amazon",8),("goodreads",4),("gr-assets",4),("shopify",2)]
BAD=["cgc","graded","slab","collection of","fanned","lot of","multiple issues","poster","statue","action figure","trade paperback","graphic novel collection","omnibus","book one","reprint","facsimile","blank cover","sketch cover","variant cover","wall art","t-shirt","mug"]
def score(e,res):
    desc=(res.get("description") or "").lower(); url=(res.get("media_url") or "").lower(); page=(res.get("page_url") or "").lower()
    if not res.get("media_url"): return -999
    kw=keywords(e); s=0
    hits=sum(1 for w in kw if w in desc or w in page or w in url)
    s+= (hits/max(len(kw),1))*50
    if e['first_issue'] and re.search(r'(#|no\.?|issue)\s*'+re.escape(e['first_issue'])+r'\b',desc+" "+page): s+=18
    if "cover" in desc: s+=8
    for d,v in PREF_DOMAINS:
        if d in url or d in page: s+=v; break
    for b in BAD:
        if b in desc: s-=22
    if "sleeve" in desc or "protective" in desc: s-=4
    if "photograph" in desc: s-=3
    if url.endswith(".heic") or ".heic" in url: s-=40
    if "?" in (res.get("media_url") or ""): s-=3
    return round(s,1)

def search(query):
    try:
        out=subprocess.run(["/opt/hatch/bin/image-search",query,"--max-results","6"],capture_output=True,text=True,timeout=60)
        return json.loads(out.stdout).get("results",[])
    except Exception as ex:
        return []
def query_for(e,alt=False):
    fi=e['first_issue']
    issue=f"#{fi}" if fi and fi.isdigit() else fi
    if alt:
        return f"{e['title_search']} {issue} comic cover scan"
    return f"{e['search_publisher']} {e['title_search']} {issue} comic book cover".strip()

def fetch_entry(e):
    cands=[]
    for alt in (False,True):
        results=search(query_for(e,alt))
        for r in results:
            r2=dict(r); r2['_score']=score(e,r); r2['_query']=query_for(e,alt); cands.append(r2)
        cands_sorted=sorted(cands,key=lambda x:x['_score'],reverse=True)
        if cands_sorted and cands_sorted[0]['_score']>=55: break
    # dedupe by media_url keep best
    seen={}
    for c in sorted(cands,key=lambda x:x['_score'],reverse=True):
        seen.setdefault(c.get("media_url"),c)
    e['candidates']=[{k:c.get(k) for k in ("media_url","page_url","description","_score","_query")} for c in list(seen.values())[:6]]
    return e

limit=int(sys.argv[1]) if len(sys.argv)>1 else len(entries)
subset=entries[:limit]
# resume: load existing manifest candidates if present
manifest_path=BASE/"manifest.json"
existing={}
if manifest_path.exists():
    try:
        for e in json.loads(manifest_path.read_text()): existing[e['id']]=e
    except: pass
todo=[e for e in subset if e['id'] not in existing or not existing[e['id']].get('candidates') or existing[e['id']]['candidates'][0]['_score']<45]
print(f"entries={len(subset)} todo={len(todo)} cached={len(subset)-len(todo)}",flush=True)
done=0
with ThreadPoolExecutor(max_workers=4) as ex:
    futs={ex.submit(fetch_entry,e):e for e in todo}
    for f in as_completed(futs):
        e=f.result(); existing[e['id']]=e; done+=1
        if done%25==0: print(done,flush=True)
out=[existing[e['id']] for e in subset if e['id'] in existing]
manifest_path.write_text(json.dumps(out,indent=1))
scores=[e['candidates'][0]['_score'] if e.get('candidates') else -999 for e in out]
import collections
print("score buckets",collections.Counter('>=70' if s>=70 else '55-69' if s>=55 else '40-54' if s>=40 else '<40' for s in scores))
for e in out:
    if not e.get('candidates') or e['candidates'][0]['_score']<45:
        print("LOW",e['id'],e['publisher'],e['series'],e['issues'], e['candidates'][0]['_score'] if e.get('candidates') else None, (e['candidates'][0].get('page_url') if e.get('candidates') else ''))
