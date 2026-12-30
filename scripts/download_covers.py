import json, io, urllib.request, urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image
BASE=Path("workspace/comic-collection"); COVERS=BASE/"covers"; COVERS.mkdir(exist_ok=True)
manifest=json.loads((BASE/"manifest.json").read_text())
# manual overrides
OVERRIDES={
 7: ("http://comicbookcritic.net/wp-content/uploads/2018/06/3003060_thumb.jpg","https://mazseal.weebly.com/blog/category/all"),
}
def try_url(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"image/png,image/jpeg,image/gif,image/webp,image/*;q=0.5","Referer":"https://example.com/"})
    with urllib.request.urlopen(req,timeout=25) as r:
        data=r.read(12_000_000)
    im=Image.open(io.BytesIO(data)); im.load()
    w,h=im.size; ratio=w/h
    if w<160 or h<220 or not (0.42<=ratio<=0.98):
        raise ValueError(f"bad dims {w}x{h}")
    im=im.convert("RGB")
    if w>380: im=im.resize((380,int(h*380/w)),Image.LANCZOS)
    return im
def process(e):
    dest=COVERS/f"{e['id']:03d}.jpg"
    cands=[]
    if e['id'] in OVERRIDES:
        u,p=OVERRIDES[e['id']]; cands.append({"media_url":u,"page_url":p,"_score":99,"description":"manual override"})
    cands+=e.get("candidates",[])
    errors=[]
    for c in cands:
        try:
            im=try_url(c["media_url"])
            im.save(dest,"JPEG",quality=78,optimize=True)
            e["cover_file"]=f"covers/{dest.name}"; e["cover_source_url"]=c.get("page_url"); e["cover_media_url"]=c.get("media_url")
            e["cover_score"]=c.get("_score"); e["cover_desc"]=(c.get("description") or "")[:400]
            return e,None
        except Exception as ex:
            errors.append(f"{c.get('media_url')}: {ex}")
    e["cover_file"]=None; e["cover_errors"]=errors
    return e,errors
fails=[]
with ThreadPoolExecutor(max_workers=8) as ex:
    futs=[ex.submit(process,e) for e in manifest]
    for i,f in enumerate(as_completed(futs),1):
        e,err=f.result()
        if err: fails.append(e)
        if i%50==0: print(i,flush=True)
(BASE/"manifest.json").write_text(json.dumps(manifest,indent=1))
print("ok",sum(1 for e in manifest if e.get("cover_file")),"fails",len(fails))
for e in fails: print("FAIL",e['id'],e['publisher'],e['series'],e['issues'],e.get("cover_errors"))
