"""Production-intent (injection-molded) versions of P06 pinion, P07 rack and P13 handwheel,
built from the molding specs in the progress report (section 5). Local coordinates, Z = part axis."""
import sys, math, json
sys.path.insert(0, "/home/claude/prensa")
import cadquery as cq
import prensa_c2 as pc

OUT = "/home/claude/render/cat"
HEX_AC = 12.7 / math.cos(math.pi / 6)          # 14.67 across corners

def ring(ro, ri, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).circle(ro).circle(ri).extrude(z1 - z0)

def hexcut(af, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).polygon(6, af / math.cos(math.pi / 6)).extrude(z1 - z0)

# ---------------- P06 pinion (POM): rim 6 mm, web 5 mm, hub wall 5 mm, 6 ribs 3 mm
def gear_molded():
    B = pc.B
    g = cq.Workplane("XY").polyline(pc.gear_pts(pc.M, pc.Z, pc.ALPHA)).close().extrude(B)
    rf = pc.M * pc.Z / 2 - 1.25 * pc.M
    r_rim_in = rf - 6.0
    r_hub = HEX_AC / 2 + 5.0
    # hollow both faces between hub and rim, keep central web (5 mm)
    zc = B / 2
    for z0, z1 in ((-1, zc - 2.5), (zc + 2.5, B + 1)):
        g = g.cut(ring(r_rim_in, r_hub, z0, z1))
    # 6 radial ribs, 3 mm, full face width, aligned with gates
    for k in range(6):
        rib = cq.Workplane("XY").box(r_rim_in - r_hub + 1.0, 3.0, B).translate(((r_rim_in + r_hub) / 2, 0, B / 2))
        g = g.union(rib.rotate((0, 0, 0), (0, 0, 1), 30 + 60 * k))
    g = g.cut(hexcut(12.7 + 0.1, -1, B + 1))
    return g, {"r_rim_in": r_rim_in, "r_hub": r_hub, "rf": rf}

# ---------------- P07 rack (POM): 3 back pockets between 4 bosses, 3 mm under the root
def rack_molded():
    w, L = pc.rack()                       # X 0..25 (face), Y 0..16 (teeth +Y), Z 0..L
    yr = pc.Y_PL - 1.25 * pc.M - pc.Y_SB   # root plane
    depth = yr - 3.0                       # leave 3 mm under the root
    bz = pc.RACK_BOLTS_LOCAL()
    side = 2.0
    for za, zb_ in zip(bz[:-1], bz[1:]):
        pk = cq.Workplane("XY").box(pc.B - 2 * side, depth + 0.1, (zb_ - za) - 2.0).translate((pc.B / 2, depth / 2 - 0.05, (za + zb_) / 2))
        pk = pk.edges("|Y").fillet(1.0)
        w = w.cut(pk)
    # 4 bosses OD 7 (wall 1.5) for M3 inserts, standing in the cross walls, with 2 small gussets each
    for z in bz:
        boss = cq.Workplane("XZ").workplane(offset=0).center(pc.B / 2, z).circle(3.5).extrude(-depth)
        w = w.union(boss)
        w = w.cut(cq.Workplane("XZ").workplane(offset=0.1).center(pc.B / 2, z).circle(2.05).extrude(-(depth + 2)))
    return w, {"depth": depth, "yr": yr, "L": L}

# ---------------- P13 handwheel (PA6-GF30): U spokes 16x10, walls 3, centre rib 1.8, ribbed hub, bosses + gussets
def wheel_molded():
    R = pc.R_W
    H = 10.0
    r_in, r_out = HEX_AC / 2 + 3.0, 18.0
    w = ring(r_in, HEX_AC / 2 - 0.5, 0, 16)                 # inner hub ring (around hex)
    w = w.union(ring(r_out, r_out - 3.0, 0, H))             # outer hub ring
    for k in range(6):                                      # 6 hub ribs, 1.8 mm
        rib = cq.Workplane("XY").box(r_out - r_in + 1.0, 1.8, H).translate(((r_out + r_in) / 2, 0, H / 2))
        w = w.union(rib.rotate((0, 0, 0), (0, 0, 1), 60 * k))
    angs = [90, 210, 330]
    for a in angs:
        L = R - r_out + 1.0
        sp = cq.Workplane("XY").box(L, 16, H).edges("|X and >Z").fillet(1.0).translate((r_out - 1.0 + L / 2, 0, H / 2))
        sp = sp.cut(cq.Workplane("XY").box(L + 2, 10, H - 3.0 + 0.1).translate((r_out - 1.0 + L / 2, 0, (H - 3.0) / 2 - 0.05)))
        sp = sp.union(cq.Workplane("XY").box(L, 1.8, H).translate((r_out - 1.0 + L / 2, 0, H / 2)))   # centre rib
        # gussets at spoke-hub junction (triangular, 1.8 mm)
        for s in (1, -1):
            y0, y1 = 8.0, 15.0
            pts = [(math.sqrt(r_out ** 2 - y0 ** 2) - 0.5, s * y0), (r_out + 9.0, s * y0),
                   (math.sqrt(r_out ** 2 - y1 ** 2) - 0.5, s * y1)]
            sp = sp.union(cq.Workplane("XY").polyline(pts).close().extrude(H - 2.0))
        boss = cq.Workplane("XY").center(R, 0).circle(7.0).extrude(H)
        sp = sp.union(boss)
        sp = sp.cut(cq.Workplane("XY").workplane(offset=-1).center(R, 0).circle(2.65).extrude(H + 2))
        sp = sp.cut(cq.Workplane("XY").workplane(offset=-1).center(R, 0).polygon(6, 8.3 / math.cos(math.pi / 6)).extrude(5.5))
        w = w.union(sp.rotate((0, 0, 0), (0, 0, 1), a))
    w = w.cut(hexcut(12.7 + 0.3, -1, 17))
    return w, {"angs": angs, "r_out": r_out, "r_in": r_in}

if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    info = {}
    for name, fn in (("gear_molded", gear_molded), ("rack_molded", rack_molded), ("wheel_molded", wheel_molded)):
        s, meta = fn()
        cq.exporters.export(s, f"{OUT}/{name}.stl", exportType="STL", tolerance=0.03, angularTolerance=0.15)
        info[name] = meta
        print(name, "ok", meta)
    json.dump(info, open(f"{OUT}/molded_info.json", "w"), indent=1)
