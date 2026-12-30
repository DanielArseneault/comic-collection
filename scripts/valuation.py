import json,re
from pathlib import Path
BASE=Path("workspace/comic-collection")
groups=json.loads((BASE/"groups.json").read_text())
# Sourced key-issue values: (title substring, issue) -> (low, mid, high, source_url, note)
KEYS=[
 ("Watchmen",1,23,31,75,"https://www.pricecharting.com/game/comic-books-watchmen/watchmen-1-1986",""),
 ("Batman-The Dark Knight",1,55,90,158,"https://www.pricecharting.com/game/comic-books-batman-the-dark-knight-returns/batman-the-dark-knight-returns-1-1986","Frank Miller; spiked Dec 2026, cooling"),
 ("Batman-The Dark Knight",2,20,35,57,"https://www.pricecharting.com/game/comic-books-batman-the-dark-knight-returns/batman-the-dark-knight-returns-2-1986",""),
 ("Batman-The Dark Knight",3,13,16,35,"https://www.pricecharting.com/game/comic-books-batman-the-dark-knight-returns/batman-the-dark-knight-returns-3-1986",""),
 ("Batman-The Dark Knight",4,11,13,38,"https://www.pricecharting.com/game/comic-books-batman-the-dark-knight-returns/batman-the-dark-knight-returns-4-1986",""),
 ("Crisis on Infinite Earths",1,9,12,31,"https://www.pricecharting.com/game/comic-books-crisis-on-infinite-earths/crisis-on-infinite-earths-1-1985",""),
 ("Crisis on Infinite Earths",7,10,15,30,"https://www.pricecharting.com/game/comic-books-crisis-on-infinite-earths/crisis-on-infinite-earths-7-1985","Death of Supergirl"),
 ("Crisis on Infinite Earths",8,3,10,26,"https://www.pricecharting.com/game/comic-books-crisis-on-infinite-earths/crisis-on-infinite-earths-8-1985","Death of Flash"),
 ("Crisis on Infinite Earths",12,6,10,23,"https://www.pricecharting.com/console/comic-books-crisis-on-infinite-earths",""),
 ("Marvel Super Heroes Secret Wars",1,28,48,65,"https://www.pricecharting.com/game/comic-books-marvel-super-heroes-secret-wars/marvel-super-heroes-secret-wars-1-1984","Spiking Dec 2026 (Doomsday)"),
 ("Marvel Super Heroes Secret Wars",8,140,260,320,"https://www.pricecharting.com/game/comic-books-marvel-super-heroes-secret-wars/marvel-super-heroes-secret-wars-8-1984","Black suit; +30% in Dec 2026"),
 ("Marvel Super Heroes Secret Wars",12,5,10,17,"https://www.pricecharting.com/game/comic-books-marvel-super-heroes-secret-wars/marvel-super-heroes-secret-wars-12-1985",""),
 ("Secret Wars 2",1,3,6,20,"https://www.pricecharting.com/game/comic-books-secret-wars-ii/secret-wars-ii-1-1985",""),
 ("The Uncanny X-Men",166,3,9,20,"https://www.pricecharting.com/game/2317536",""),
 ("The Uncanny X-Men",168,8,13,25,"https://www.pricecharting.com/game/comic-books-uncanny-x-men/uncanny-x-men-168-1983","1st Madelyne Pryor"),
 ("The Uncanny X-Men",193,3,6,15,"https://www.pricecharting.com/game/comic-books-uncanny-x-men/uncanny-x-men-193-1985",""),
 ("The Uncanny X-Men",201,5,11,20,"https://www.pricecharting.com/game/comic-books-uncanny-x-men/uncanny-x-men-201-1986","1st baby Cable"),
 ("The Uncanny X-Men",210,4,10,16,"https://www.pricecharting.com/game/comic-books-uncanny-x-men/uncanny-x-men-210-1986","1st Marauders"),
 ("Wolverine",1,55,120,160,"https://www.pricecharting.com/game/comic-books-wolverine/wolverine-1-1982","Limited series; rising"),
 ("Wolverine",4,12,23,45,"https://www.pricecharting.com/game/comic-books-wolverine/wolverine-4-1982","Limited series"),
 ("Elektra",1,5,9,15,"https://www.pricecharting.com/game/comic-books-elektra-assassin/elektra-assassin-1-1986","Elektra: Assassin"),
 ("The New Teen Titans",1,15,24,40,"https://www.pricecharting.com/game/comic-books-new-teen-titans/the-new-teen-titans-1-1980",""),
 ("The New Teen Titans",2,60,88,125,"https://www.Pricecharting.com/game/comic-books-new-teen-titans/the-new-teen-titans-2-1980","1st Deathstroke"),
 ("ROM",1,8,16,20,"https://www.pricecharting.com/game/comic-books-rom/rom-1-1979",""),
 ("Alpha Flight",1,5,9,22,"https://www.pricecharting.com/game/comic-books-alpha-flight/alpha-flight-1-1983","CPV premium"),
 ("Moon Knight",1,3,6,10,"https://www.pricecharting.com/game/comic-books-moon-knight/moon-knight-1-1985","Fist of Khonshu #1 (1985)"),
 ("Rocket Raccoon",1,6,12,22,"https://www.pricecharting.com/game/comic-books-rocket-raccoon/rocket-raccoon-1-1985",""),
 ("The Amazing Spider-Man",274,3.5,7,12,"https://www.pricecharting.com/game/comic-books-amazing-spider-man/amazing-spider-man-274-1986",""),
 ("Batman",400,10,13,21,"https://www.pricecharting.com/game/comic-books-batman/batman-400-1986","Anniversary issue"),
 ("Detective Comics",526,3,8,20,"https://www.grailmetric.com/comics/issue/37433/detective-comics-1937-526",""),
 ("Detective Comics",555,2,5,9,"https://www.nostomania.com/servlets/price-guide-and-values/Detective-Comics-(1937-2011)?cat=comics&run_id=1581&page=23",""),
 ("Flash",350,4,6,16,"https://www.pricecharting.com/game/comic-books-flash/flash-350-1985","Final issue"),
 ("Wonder Woman",329,6,11,21,"https://www.pricecharting.com/game/comic-books-wonder-woman/wonder-woman-329-1986","Final issue"),
 ("Legion of Super Heroes",300,3,6,15,"https://www.pricecharting.com/game/comic-books-legion-of-super-heroes/legion-of-super-heroes-300-1983",""),
 ("Superman",400,3.5,6,18,"https://www.pricecharting.com/game/comic-books-superman/superman-400-1984","Anniversary issue"),
 ("Action Comics",544,8,13,25,"https://www.pricecharting.com/game/2314284",""),
 ("Sgt Rock",400,5,8,15,"https://www.nostomania.com/servlets/price-guide-and-values/Sgt.-Rock-(1977-1988)?cat=comics&run_id=2604&page=4",""),
 ("X-Factor",1,5,7,12,"https://www.pricecharting.com/game/2398292",""),
 ("X-Factor",5,5,10,20,"https://www.pricecharting.com/game/comic-books-x-factor/x-factor-5-1986","1st Apocalypse cameo; cooling"),
 ("X-Factor",6,12,25,60,"https://www.pricecharting.com/game/2398399","1st full Apocalypse; softening, CPV ~$51"),
 ("The New Mutants",1,6,8,17,"https://www.pricecharting.com/console/comic-books-new-mutants",""),
 ("The New Mutants",18,4,5.5,14,"https://www.pricecharting.com/game/2394276","1st Warlock"),
 ("Web of Spider-Man",1,13,24,30,"https://www.pricecharting.com/game/comic-books-web-of-spider-man/web-of-spider-man-1-1985","4 copies of #1 in run"),
 ("Peter Parker the Spectacular Spider-Man",99,8,18,27,"https://www.pricecharting.com/game/comic-books-spectacular-spider-man/the-spectacular-spider-man-99-1985","1st Spot"),
 ("Peter Parker the Spectacular Spider-Man",100,3,7.5,23,"https://www.pricecharting.com/game/2396925",""),
 ("Star Wars",100,6,9,15,"https://www.pricecharting.com/game/comic-books-star-wars/star-wars-100-1985","Final issue"),
 ("The Transformers",1,30,49,100,"https://www.pricecharting.com/game/comic-books-transformers/the-transformers-1-1984","Printing/variant swings value hugely"),
 ("Cloak and Dagger",1,5,7,15,"https://www.pricecharting.com/game/comic-books-cloak-and-dagger/cloak-and-dagger-1-1983",""),
 ("Firestar",1,5,8.5,10,"https://www.pricecharting.com/game/3357407","Rising fall 2026"),
 ("Kitty Pryde and Wolverine",1,3,5,10,"https://www.pricecharting.com/game/2450844","Newsstand ~3x"),
 ("Longshot",1,10,17,25,"https://www.pricecharting.com/game/comic-books-longshot/longshot-1-1985",""),
 ("Ghost Rider",81,5,12,25,"https://www.pricecharting.com/game/comic-books-ghost-rider/ghost-rider-81-1983","Final issue"),
 ("Booster Gold",1,15,30,45,"https://www.pricecharting.com/game/comic-books-booster-gold/booster-gold-1-1986",""),
 ("Blue Beetle",1,5,10,15,"https://www.pricecharting.com/game/comic-books-blue-beetle/blue-beetle-newsstand-1-1986",""),
 ("Omega Men",3,30,52,75,"https://www.pricecharting.com/game/comic-books-omega-men/omega-men-3-1983","1st Lobo"),
 ("Elvira's House of Mystery",1,20,42,80,"https://www.pricecharting.com/game/comic-books-elvira%27s-house-of-mystery/elvira%27s-house-of-mystery-1-1986","Bolland cover"),
 ("Nexus",1,16,29,52,"https://www.pricecharting.com/game/comic-books-nexus/nexus-1-1981","Capital Comics"),
 ("Thundercats",1,25,50,80,"https://www.grailmetric.com/comics/issue/76201/thundercats-1985-1","Star Comics"),
 ("Masters of the Universe",1,15,30,55,"https://www.pricecharting.com/game/comic-books-masters-of-the-universe/masters-of-the-universe-1-1986","Star Comics (not DC mini)"),
 ("Peter Porker the Spectacular Spider-Ham",1,8,15,30,"https://www.pricecharting.com/game/comic-books-peter-porker-the-spectacular-spider-ham/peter-porker-the-spectacular-spider-ham-1-1985",""),
 ("Ewoks",1,6,15,35,"https://www.pricecharting.com/game/comic-books-ewoks/ewoks-1-1985",""),
 ("Muppet Babies",1,5,12,18,"https://www.PriceCharting.com/game/comic-books-muppet-babies/muppet-babies-1-1985","CPV premium"),
 ("Strawberry Shortcake",1,6,16,31,"https://www.pricecharting.com/game/comic-books-strawberry-shortcake/strawberry-shortcake-1-1985","CPV premium"),
 ("Mask",1,5,12,25,"https://www.pricecharting.com/game/comic-books-mask/mask-1-1985",""),
 ("Batman and the Outsiders",1,5,10,20,"https://www.pricecharting.com/game/comic-books-batman-and-the-outsiders/batman-and-the-outsiders-1-1983",""),
 ("Infinity Inc",1,5,10,15,"https://www.mycomicshop.com/search?minyr=1983&maxyr=1985&tid=103241",""),
 ("Groo the Wanderer",1,4,10,15,"https://www.PriceCharting.com/game/comic-books-groo-the-wanderer/groo-the-wanderer-1-1985","Epic vol 2"),
]
# graphic novels (holding descriptor) sourced/tiered
GN={"The New Mutants":(21,27,44)}  # GN #4 first print
def parse(s):
    out=[]
    for part in str(s).split(','):
        p=part.strip(); m=re.match(r'^(\d+)-(\d+)$',p)
        if m: out+=list(range(int(m[1]),int(m[2])+1))
        elif p.isdigit(): out.append(int(p))
    return out
def tier(g,h,issue):
    """per-issue raw (low,mid,high) for non-key issues"""
    pub=g['publisher']; title=g['title'].lower()
    if 'graphic novel' in (h['descriptor'] or '').lower(): return (6,12,25)
    if 'annual' in title or 'special' in title: return (1.5,3.5,8)
    if pub in ('Marvel','DC'):
        if issue==1: return (2,4.5,10)
        return (1,2.2,5)
    if pub=='Star': return (2,4,10) if issue==1 else (1.5,3,7)
    if pub in ('Epic','Eclipse','First','Pacific','Capital','Comico','Americomics','Archie','Blackthorne','Red Circle','Beanworld'):
        return (2,4,9) if issue==1 else (1.2,2.5,6)
    return (1,2,5)
keymap={}
for title,issue,lo,mid,hi,url,note in KEYS:
    keymap.setdefault(title.lower(),{})[issue]=(lo,mid,hi,url,note)
out=[]
for g in groups:
    lo=mid=hi=0; keys=[]
    for h in g['holdings']:
        issues=parse(h['issues']) or [None]
        # qty applies to the holding; notes like 'two of #1' handled as +1 extra copy of that issue at tier/key
        for issue in issues:
            k=None
            for t,mp in keymap.items():
                if (g['title'].lower().startswith(t) or g['title'].lower().startswith('the '+t)) and issue in mp and ('annual' not in g['title'].lower() or 'annual' in t):
                    # Wolverine limited only (descriptor check), Elektra etc.
                    if t=='wolverine' and 'limited' not in (h['descriptor'] or '').lower() and g['unique_issues']>4: continue
                    k=mp[issue]; break
            if 'graphic novel' in (h['descriptor'] or '').lower() and g['title'] in GN:
                a,b,c=GN[g['title']]; vals=(a,b,c)
            elif k:
                vals=k[:3]
                if h['qty']>=1: keys.append({"issue":issue,"low":k[0],"mid":k[1],"high":k[2],"source":k[3],"note":k[4],"box":h['box'],"copies":h['qty']})
            else:
                vals=tier(g,h,issue or 0)
            lo+=vals[0]*h['qty']; mid+=vals[1]*h['qty']; hi+=vals[2]*h['qty']
        # extra copies mentioned in notes: 'two of #X' = +1, 'three of #X' = +2, 'four of #1'
        for word,num in re.findall(r'(two|three|four) of #(\d+)',h['notes'] or ''):
            extra={'two':1,'three':2,'four':3}[word]; issue=int(num)
            k=None
            for t,mp in keymap.items():
                if (g['title'].lower().startswith(t) or g['title'].lower().startswith('the '+t)) and issue in mp and ('annual' not in g['title'].lower() or 'annual' in t): k=mp[issue]; break
            vals=k[:3] if k else tier(g,h,issue)
            lo+=vals[0]*extra; mid+=vals[1]*extra; hi+=vals[2]*extra
    out.append({**{k:g[k] for k in ('id','title','publisher','boxes','issues_summary','cover_id')},
                "value_low":round(lo),"value_mid":round(mid),"value_high":round(hi),"keys":keys})
out.sort(key=lambda x:-x['value_mid'])
tot={k:sum(x[k] for x in out) for k in ('value_low','value_mid','value_high')}
print("TOTAL USD",tot,"CAD@1.39",{k:round(v*1.39) for k,v in tot.items()})
for x in out[:25]: print(x['title'],x['issues_summary'],x['value_low'],x['value_mid'],x['value_high'])
import collections
for field in ('publisher',):
    agg=collections.defaultdict(int)
    for x in out: agg[x[field]]+=x['value_mid']
    print(field,sorted(agg.items(),key=lambda kv:-kv[1]))
boxagg=collections.defaultdict(float)
for g,x in zip(sorted(groups,key=lambda g:g['id']),sorted(out,key=lambda x:x['id'])):
    pass
(BASE/"valuation.json").write_text(json.dumps({"currency":"USD","cad_rate":1.39,"as_of":"2026-12-30","total":tot,"titles":out},indent=1))
