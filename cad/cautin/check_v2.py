import sys
sys.path.insert(0,'/home/claude/prensa'); sys.path.insert(0,'/home/claude/prensa/cautin')
import cadquery as cq, trimesh, prensa_c2 as pc, buje_cautin as bc
def vol(a,b):
    try: return sum(s.Volume() for s in a.intersect(b).solids().vals())
    except Exception: return -1
for f in ('buje_cautin_B20.2.stl','buje_cautin_B20.2_collarin.stl'):
    t=trimesh.load(f); n,a,c=t.face_normals,t.area_faces,t.triangles_center
    print(f,'cerrado',t.is_watertight,'cuerpos',len(t.split(only_watertight=False)),'vol cm3',round(t.volume/1000,1),'bounds',t.bounds.round(1).tolist(),
          'voladizo>46° mm2',round(a[(n[:,2]<-0.72)&(c[:,2]>t.bounds[0][2]+0.2)].sum(),1))
B, C = bc.buje(21.0), bc.collarin(21.0)
fixed, moving, _ = pc.build(); p16 = moving(0)['montaje_8250']
# 1) montaje del buje: entra desde abajo por la P16 hasta asentar
worst = max(vol(B.translate((0,0,-d)), p16) for d in range(0, 101, 4))
print('buje subiendo por la P16 (0..100 mm): interferencia máx mm3 =', round(worst,2))
print('cuello Ø%.1f por agujero Ø29: %.2f mm de aire radial' % (bc.D_NECK, (29-bc.D_NECK)/2))
# 2) collarín bajando por arriba hasta su lugar
worst = max(vol(C.translate((0,0,d)), B) for d in range(0, 61, 4))
print('collarín bajando sobre el tubo: interferencia máx mm3 =', round(worst,2))
print('collarín vs P16 en posición:', round(vol(C, p16),2))
# 3) barrido con todo el ensamble
for z in range(0,61,10):
    mv=moving(float(z)); hits=[]
    for nm, P in (('buje',B),('collarin',C)):
        P=P.translate((0,0,-z))
        for k,v in list(fixed.items())+([(k,v) for k,v in mv.items() if k not in ('buje_roscado','REF_dremel_8250')] if z==0 else []):
            x=vol(P,v)
            if x>0.05: hits.append((nm,k,round(x,1)))
    print('dz=%02d'%z, hits or 'sin interferencia')
# 4) rango de la pinza: 4 ranuras de 1.6 mm cerradas -> reducción de diámetro
db=21.0-bc.APRIETE; red=4*bc.W_RAN/3.14159
print('agarre: barreno Ø%.1f, la pinza cierra hasta ~Ø%.1f -> mangos ~%.1f a %.1f mm' % (db, db-red, db-red+0.3, db-0.1))
