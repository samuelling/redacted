"""Text screen over every described photograph in the corpus. Writes screen.json: {pass:[[file_key, dataset]], counts}."""
import duckdb, re, collections, json, sys
c=duckdb.connect(); c.execute("PRAGMA threads=2")
D="read_parquet('data/documents/*.parquet')"
rows=c.execute(f"select file_key, dataset, document_type, additional_notes from {D} where is_photo and length(additional_notes)>40").fetchall()
PEOPLE = re.compile(r"\b(person|persons|people|man|men|woman|women|girl|girls|boy|boys|child|children|kid|kids|teen|teens|teenager|baby|infant|individual|individuals|someone|figure|figures|silhouette|body|bodies|face|faces|torso|skin|hair|hand|hands|arm|arms|leg|legs|shoulder|shoulders|chest|wearing|selfie|subject|subject's|lady|male|female|guy|human)\b", re.I)
SEXUAL = re.compile(r"\b(nude|naked|nudity|topless|undressed|unclothed|bare|breast|breasts|buttocks|genital|genitals|sex|sexual|erotic|explicit|pornographic|lingerie|underwear|bikini|swimsuit|bra|panties|intimate|provocative|suggestive|pose|posing)\b", re.I)
PICTURES = re.compile(r"\b(framed|frame|frames|painting|paintings|portrait|portraits|poster|posters|artwork|artworks|statue|statues|sculpture|sculptures|bust|busts|magazine|magazines|mural|collage|album|albums|polaroid|polaroids|photographs|photos|pictures|drawing|drawings|sketch|figurine|figurines|mannequin|doll|dolls|canvas|art)\b", re.I)
DOCT = {'email','email header','imessage','document','passport','mms','instagram post','article','bank statement','report','folder','passport page','magazine cover','book cover','cover page','drawing','map','site plan'}
cnt=collections.Counter(); keep=[]; status={}
for k,ds,t,n in rows:
    if SEXUAL.search(n): s='undress'
    elif PEOPLE.search(n): s='person'
    elif (t or '').lower() in DOCT: s='doc'
    elif PICTURES.search(n): s='pictures'
    else: s='pass'
    cnt[s]+=1; status[k]=s
    if s=='pass' and re.match(r'DataSet\d+$', ds or '') and k.startswith('EFTA'): keep.append([k, ds])
json.dump({'pass':keep,'counts':cnt}, open(sys.argv[1],'w'))
json.dump(status, open(sys.argv[1].replace('.json','_status.json'),'w'))
print(cnt, len(keep), collections.Counter(d for _,d in keep).most_common())
