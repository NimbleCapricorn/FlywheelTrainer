import assembly as A, itertools, sys
P=A.parts
bbs=[s.BoundingBox() for _,s,_,_ in P]
def ov(a,b):
    return a.xmin<b.xmax and b.xmin<a.xmax and a.ymin<b.ymax and b.ymin<a.ymax and a.zmin<b.zmax and b.zmin<a.zmax
hits=[]
for i,j in itertools.combinations(range(len(P)),2):
    if not ov(bbs[i],bbs[j]): continue
    try:
        v=P[i][1].intersect(P[j][1]).Volume()
    except Exception as e:
        v=-1
    if abs(v)>20: hits.append((round(v),P[i][0],P[j][0]))
for h in sorted(hits,reverse=True): print(h)
