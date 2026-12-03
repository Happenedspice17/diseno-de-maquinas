import sys
sys.path.insert(0,'/home/claude/prensa'); sys.path.insert(0,'/home/claude/prensa/cautin')
import cadquery as cq, prensa_c2 as pc, buje_cautin as bc
def vol(a,b):
    try: return sum(s.Volume() for s in a.intersect(b).solids().vals())
    except Exception: return -1
B = bc.buje(21.0); fixed, moving, _ = pc.build(); p16 = moving(0)['montaje_8250']
print('sube por la P16 0..100 mm, interferencia máx:', round(max(vol(B.translate((0,0,-d)), p16) for d in range(0,101,4)),2))
for z in (0,30,60):
    mv=moving(float(z)); P=B.translate((0,0,-z)); hits=[]
    for k,v in list(fixed.items())+([(k,v) for k,v in mv.items() if k not in ('buje_roscado','REF_dremel_8250')] if z==0 else []):
        x=vol(P,v)
        if x>0.05: hits.append((k,round(x,1)))
    print('dz=%02d'%z, hits or 'sin interferencia')
