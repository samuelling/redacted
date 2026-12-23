import json,re,os,gzip,urllib.request,concurrent.futures as cf,collections
exec(open('pick.py').read().split("fold=")[0].replace("print(","(lambda *a:None)("))
M=json.load(open('meta_sel.json')); P=json.load(gzip.open('object-paths.json.gz')); bad=re.compile(r"mario|pokemon|pikachu|disney|marvel|batman|spider|star ?wars|minecraft|roblox|fortnite|among us|sonic|zelda|kirby|hello kitty|harry potter|simpson|lego|coca|pepsi|nike|adidas|gucci|louis|prada|chanel|apple|iphone|ipad|playstation|xbox|nintendo|sony|samsung|starbucks|ikea|supreme|anime|gun|weapon|zombie|horror|blood|skull|nude|naked|sexy|girl|woman|man\b|boy|kid|child|baby|character|avatar|sculpture|statue|bust|low ?poly pack|pack\b|collection|scene|room|house|animated|game ?ready pack|set of|kawaii|cute|cartoon",re.I)
by=collections.defaultdict(list)
for u,m in M.items():
    if m['lic'] not in('by','cc0') or m['age'] or (m['anim'] or 0)>0: continue
    f=m['faces'] or 0; s=m['size'] or 0
    if not 150<=f<=90000 or not 5000<s<9_000_000: continue
    if bad.search(' '.join([m['name'] or '',m['tags'],m['desc'][:120]])): continue
    q=min(m['likes'],60)/60+(.8 if (m['tex'] or 0)>0 else 0)+(.35 if 1500<f<40000 else 0)-(.3 if s>6e6 else 0); by[m['c']].append((q,u))
sel=[]
for c,(size,k) in C.items(): L=sorted(by[c],reverse=True)[:max(k+1,int(k*1.35))]; sel+=[u for _,u in L]
print(len(sel),'chosen',sum((M[u]['size'] or 0) for u in sel)//1_000_000,'MB'); os.makedirs('glb',exist_ok=True)
def get(u):
    p=f'glb/{u}.glb'
    if os.path.exists(p) and os.path.getsize(p)>1000: return 1
    for _ in range(3):
        try: d=urllib.request.urlopen('https://huggingface.co/datasets/allenai/objaverse/resolve/main/'+P[u],timeout=120).read(); open(p,'wb').write(d); return 1
        except Exception as e: err=e
    return 0
with cf.ThreadPoolExecutor(10) as ex: r=list(ex.map(get,sel))
json.dump({u:dict(M[u],m=C[M[u]['c']][0]) for u,k in zip(sel,r) if k},open('chosen.json','w')); print('got',sum(r))
