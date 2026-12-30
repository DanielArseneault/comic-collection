import json, subprocess, re, io, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image
BASE=Path("workspace/comic-collection")
manifest=json.loads((BASE/"manifest.json").read_text())
by={e['id']:e for e in manifest}
FIX_IDS=[13,15,21,22,33,41,42,45,47,57,91,95,96,98,103,105,109,110,111,131,132,143,151,164,178,182,183,190,191,195,202,210,215,220,222,235,274,282,283,291,296,297,298,303,305,307,310,326,342,347,351]
# custom queries where generic era search won't cut it
CUSTOM={
110:"DC Comics V #6 July 1985 Visitors are our friends cover",
131:"DC Who's Who The Definitive Directory DC Universe #1 1985 cover",
132:"DC Who's Who #6 1985 Definitive Directory cover",
143:"Eclipse Aztec Ace #1 1984 comic cover",
222:"Marvel Graphic Novel #4 The New Mutants 1982 cover",
235:"Marvel Graphic Novel #16 The Aladdin Effect She-Hulk cover",
326:"Marvel Two-in-One #98 1983 comic cover",
351:"Star Comics Muppets Take Manhattan #1 1984 cover",
13:"Legend of Wonder Woman #1 1986 DC Perez comic cover",
15:"Blue Beetle #1 1986 DC Ted Kord comic cover",
21:"Aquaman #1 1986 DC four issue mini series cover",
22:"Booster Gold #1 1986 DC comic cover",
47:"Supergirl Movie Special #1 1984 DC comic cover",
57:"Superboy #4 1980 DC comic cover",
96:"Amethyst Princess of Gemworld #1 1983 DC cover",
103:"Amethyst Princess of Gemworld #1 1983 DC cover",
111:"Amethyst #6 1985 DC comic cover",
195:"Eternals #1 1985 Marvel twelve issue limited series cover",
215:"Life of Captain Marvel #1 1985 Marvel Mar-Vell cover",
274:"The Thing #1 1983 Marvel comic cover",
291:"West Coast Avengers #1 1984 Marvel four issue limited series cover",
303:"West Coast Avengers #1 1985 Marvel ongoing series cover",
342:"Strawberry Shortcake #1 1985 Star Comics cover",
347:"Ewoks #1 1985 Star Comics cover",
}
BAD=["cgc","graded","slab","fanned","lot of","multiple","poster","trade paperback","omnibus","reprint","facsimile","variant","collection of","grid","set of"]
def era_score(desc,page):
    s=0; txt=(desc+" "+page).lower()
    years=[int(y) for y in re.findall(r'\b(19[6-9]\d|20[0-2]\d)\b',txt)]
    if any(1978<=y<=1990 for y in years): s+=35
    if any(y>=2001 for y in years): s-=60
    for b in BAD:
        if b in txt: s-=35
    if "cover" in txt: s+=8
    return s
def search(q):
    try:
        out=subprocess.run(["/opt/hatch/bin/image-search",q,"--max-results","6"],capture_output=True,text=True,timeout=60)
        return json.loads(out.stdout).get("results",[])
    except Exception: return []
def fetch(e):
    q=CUSTOM.get(e['id']) or f"{e['search_publisher']} {e['title_search']} #{e['first_issue']} 1985 vintage comic book cover"
    q2=f"{e['title_search']} #{e['first_issue']} 1984 1986 comic cover scan"
    cands=[]
    for query in (q,q2):
        for r in search(query):
            if r.get("media_url"):
                kw=[w for w in re.findall(r"[a-z0-9']+",e['title_search'].lower()) if len(w)>2 and w not in ("the","and","of")]
                desc=(r.get("description") or "").lower(); page=(r.get("page_url") or "").lower()
                hits=sum(1 for w in kw if w in desc or w in page)
                sc=hits/max(len(kw),1)*45+era_score(desc,page)
                if e['first_issue'] and re.search(r'(#|no\.?|issue)\s*'+re.escape(e['first_issue'])+r'\b',desc+" "+page): sc+=15
                cands.append({**r,"_score":round(sc,1),"_query":query})
    # also include old candidates rescored
    for c in e.get("candidates",[]):
        c2=dict(c); c2["_score"]=c.get("_score",0)+era_score((c.get("description") or "").lower(),(c.get("page_url") or "").lower())
        cands.append(c2)
    seen={}
    for c in sorted(cands,key=lambda x:x["_score"],reverse=True): seen.setdefault(c["media_url"],c)
    e["candidates"]=[{k:c.get(k) for k in ("media_url","page_url","description","_score","_query")} for c in list(seen.values())[:8]]
    return e
with ThreadPoolExecutor(max_workers=4) as ex:
    list(ex.map(fetch,[by[i] for i in FIX_IDS]))
# download top viable for fixed ids
def try_url(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"image/*","Referer":"https://example.com/"})
    with urllib.request.urlopen(req,timeout=25) as r: data=r.read(12_000_000)
    im=Image.open(io.BytesIO(data)); im.load(); w,h=im.size
    if w<160 or h<220 or not (0.42<=w/h<=0.98): raise ValueError(f"{w}x{h}")
    im=im.convert("RGB")
    if w>320: im=im.resize((320,int(h*320/w)),Image.LANCZOS)
    return im
for i in FIX_IDS:
    e=by[i]; done=False
    for c in e["candidates"]:
        try:
            im=try_url(c["media_url"]); im.save(BASE/f"covers/{i:03d}.jpg","JPEG",quality=74,optimize=True)
            e["cover_file"]=f"covers/{i:03d}.jpg"; e["cover_source_url"]=c.get("page_url"); e["cover_media_url"]=c["media_url"]; e["cover_score"]=c["_score"]; e["cover_desc"]=(c.get("description") or "")[:400]
            print(i,e["series"],e["issues"],"score",c["_score"],c.get("page_url")); done=True; break
        except Exception as ex: pass
    if not done: print("STILL FAIL",i,e["series"])
# Star Masters #3: square product photo, crop centre portrait
e=by[3]
for c in e["candidates"]:
    try:
        req=urllib.request.Request(c["media_url"],headers={"User-Agent":"Mozilla/5.0","Referer":"https://example.com/"})
        with urllib.request.urlopen(req,timeout=25) as r: data=r.read(12_000_000)
        im=Image.open(io.BytesIO(data)).convert("RGB"); w,h=im.size
        cw=int(h*0.66); im=im.crop(((w-cw)//2,0,(w+cw)//2,h)); im.thumbnail((320,520),Image.LANCZOS)
        im.save(BASE/"covers/003.jpg","JPEG",quality=74,optimize=True)
        e["cover_file"]="covers/003.jpg"; e["cover_source_url"]=c.get("page_url"); e["cover_media_url"]=c["media_url"]
        print(3,"cropped",c.get("page_url")); break
    except Exception as ex: print(3,ex)
(BASE/"manifest.json").write_text(json.dumps(manifest,indent=1))
print("covers",sum(1 for e in manifest if e.get("cover_file")),"/",len(manifest))
