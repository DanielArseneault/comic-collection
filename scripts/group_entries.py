import json,re,collections
from pathlib import Path
BASE=Path("workspace/comic-collection")
m=json.loads((BASE/"manifest.json").read_text())
def descriptor(e):
    s=e['series_clean']; parts=[]
    for p in re.findall(r'\(([^)]*)\)',s): parts.append(p)
    mm=re.search(r',\s*((?:four|five|six|seven|eight|nine|twelve|three|two)[ -](?:part|issue)[^,]*)$',s,re.I)
    if mm: parts.append(mm.group(1))
    if str(e['notes']).strip()=='Graphic Novel': parts.append('Graphic Novel')
    if str(e['notes']).strip() in ('1985','1986'): parts.append(str(e['notes']).strip())
    return '; '.join(parts)
def base_key(e):
    s=e['series_clean'].lower()
    s=re.sub(r'\([^)]*\)','',s)
    s=re.sub(r',?\s*(four|five|six|seven|eight|nine|twelve|three|two)[ -](part|issue)[^,]*','',s)
    s=s.replace('spiderman','spider-man').replace('spider man','spider-man')
    s=re.sub(r'\s+',' ',s).strip(' ,-')
    s=re.sub(r'^the ','',s)
    # title-change / variant normalizations
    s=s.replace('firestorm the nuclear man','firestorm')
    s=s.replace('amazing spider-man annual','spider-man annual').replace('spider-man, annual','spider-man annual')
    s=s.replace('new teen titans, annual','new teen titans annual')
    s=s.replace('legion of super heroes, annual','legion of super heroes annual')
    s=s.replace('alpha flight, annual','alpha flight annual')
    s=s.replace('batman and the outsiders, annual','batman and the outsiders annual').replace('batman and the outsiders-annual','batman and the outsiders annual')
    s=s.replace('-annual',' annual').replace('new mutants, annual','new mutants annual')
    s=s.replace('web of spider-man, annual','web of spider-man annual')
    s=s.replace('rom, annual','rom annual')
    # indexes are their own publications, not the series they index
    if 'official marvel index' in e['series_clean'].lower() and 'index' not in s: s+=' (official marvel index)'
    pub=e['search_publisher'] or e['publisher']
    return (pub,s)
def display_title(items):
    cands=[]
    for e in items:
        s=re.sub(r'\([^)]*\)','',e['series_clean'])
        s=re.sub(r',?\s*(four|five|six|seven|eight|nine|twelve|three|two)[ -](part|issue).*$','',s,flags=re.I).strip(' ,-')
        cands.append(s)
    # prefer a title with leading The if any, else shortest
    with_the=[c for c in cands if c.lower().startswith('the ')]
    t=min(with_the or cands,key=len).replace('-Annual',' Annual')
    if any('Official Marvel Index' in descriptor(e) for e in items) and 'Index' not in t: t+=' (Official Marvel Index)'
    return t
def parse_issues(s):
    out=[]
    for part in str(s).split(','):
        part=part.strip(); mm=re.match(r'^(\d+)-(\d+)$',part)
        if mm: out+=list(range(int(mm.group(1)),int(mm.group(2))+1))
        elif part.isdigit(): out.append(int(part))
    return out
def merge_ranges(nums):
    nums=sorted(set(nums)); 
    if not nums: return ""
    ranges=[]; start=prev=nums[0]
    for n in nums[1:]:
        if n==prev+1: prev=n
        else: ranges.append((start,prev)); start=prev=n
    ranges.append((start,prev))
    return ', '.join(str(a) if a==b else f"{a}-{b}" for a,b in ranges)
groups_map=collections.defaultdict(list)
for e in m: groups_map[base_key(e)].append(e)
groups=[]
for (pub,key),items in groups_map.items():
    items_sorted=sorted(items,key=lambda e:(min(parse_issues(e['issues']) or [9999]),e['box']))
    all_nums=[n for e in items for n in parse_issues(e['issues'])]
    non_numeric=[e['issues'] for e in items if not parse_issues(e['issues'])]
    # representative cover: holding with lowest first issue, prefer a real #1
    cover=min(items,key=lambda e:(min(parse_issues(e['issues']) or [9999]),-(e['qty'] or 1)))
    groups.append({
      "key":key,"title":display_title(items),"publisher":pub,
      "publisher_listed":sorted(set(e['publisher'] for e in items)),
      "cover_id":cover['id'],"cover_source_url":cover.get('cover_source_url'),
      "boxes":sorted(set(e['box'] for e in items)),
      "issues_summary":merge_ranges(all_nums) or ', '.join(non_numeric),
      "unique_issues":len(set(all_nums))+len(non_numeric),
      "est_issues":sum(e['est_issues'] for e in items),
      "holdings":[{"entry_id":e['id'],"issues":e['issues'],"box":e['box'],"qty":e['qty'] or 1,
                   "notes":e['notes'] if str(e['notes']) not in ('1985','1986','Graphic Novel') else "",
                   "descriptor":descriptor(e),"series_as_listed":e['series']} for e in items_sorted],
    })
groups.sort(key=lambda g:g['title'].lower())
for i,g in enumerate(groups,1): g['id']=i
(BASE/"groups.json").write_text(json.dumps(groups,indent=1))
multi=[g for g in groups if len(g['holdings'])>1]
print("entries",len(m),"groups",len(groups),"multi",len(multi))
for g in multi: print(g['publisher'],g['title'],'#'+g['issues_summary'],'boxes',g['boxes'],[(h['issues'],h['box']) for h in g['holdings']])
