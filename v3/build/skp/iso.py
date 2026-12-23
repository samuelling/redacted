import numpy as np, json, sys
d=np.load('White_House_New.npz'); n=json.loads(str(d['names'])); out={}; names=[]; k2=0
bad=('Tree','Bush','Shrub','Pine','Oak','Holly','Norfork','car','2D_','Flowers','Roses','impatiens','Man','Woman','Marine','Secret','Barbara','Jenna','Andy','GPB','Gate','Fence','fence','Blank','PLanter','Hyrdant','Chair','Table','Dress')
for k,(m,c) in enumerate(n):
    if any(b in c for b in bad): continue
    T=d[f't{k}']; g=T.mean(1); keep=(g[:,0]>-116)&(g[:,0]<-59)&(g[:,1]>-58)&(g[:,1]<1)&(g[:,2]>-1.5)&(g[:,2]<34)
    ext=(T.max(1)-T.min(1)).max(1); keep&=ext<70
    if keep.sum(): out[f't{k2}']=T[keep]; names.append((m,c)); k2+=1
np.savez_compressed('house_ext.npz',names=json.dumps(names),**out); import shutil; shutil.copy('White_House_New.npz.json','house_ext.npz.json')
print(sum(len(v) for v in out.values())); 
from collections import Counter
C=Counter(); 
for k,(m,c) in enumerate(names): C[c]+=len(out[f't{k}'])
print(C.most_common(60))
